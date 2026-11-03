-- Render ```mermaid code blocks to inline SVG with mermaid-cli (mmdc), so
-- the diagrams display without JavaScript or a network connection.
--
-- Each diagram is rendered with both the light and dark config for the
-- current mdviewp theme (metadata field `mdviewp-theme`), and CSS shows the
-- one that matches the colour scheme. Renders are cached by content hash.

local path = require("pandoc.path")
local system = require("pandoc.system")

local data_dir = PANDOC_STATE.user_data_dir
local config_dir = path.join({ data_dir, "mdviewp", "mermaid" })
local fonts_conf = path.join({ data_dir, "mdviewp", "fonts", "fonts.conf" })
local cache_dir = path.join({
    os.getenv("XDG_CACHE_HOME") or path.join({ os.getenv("HOME"), ".cache" }),
    "mdviewp", "mermaid",
})

local STYLE = [[
<style>
.mermaid-diagram { margin: 0 0 1.1em; text-align: center; }
.mermaid-diagram svg { max-width: 100%; height: auto; }
.mermaid-dark { display: none; }
@media (prefers-color-scheme: dark) {
  .mermaid-light { display: none; }
  .mermaid-dark { display: block; }
}
</style>
]]

local theme = "default"
local count = 0
local failed = false

local function read_file(file_path)
    local f = io.open(file_path, "rb")
    if not f then
        return nil
    end
    local contents = f:read("a")
    f:close()
    return contents
end

local function write_file(file_path, contents)
    local f = assert(io.open(file_path, "wb"))
    f:write(contents)
    f:close()
end

local function render(source, scheme, svg_id)
    local config = path.join({ config_dir, theme .. "-" .. scheme .. ".json" })
    local config_text = read_file(config)

    local key = pandoc.sha1(table.concat({ source, config_text or "", svg_id }, "\0"))
    local cached = path.join({ cache_dir, key .. ".svg" })
    local svg = read_file(cached)
    if svg then
        return svg
    end

    svg = system.with_temporary_directory("mdviewp-mermaid", function(tmp)
        local input = path.join({ tmp, "diagram.mmd" })
        local output = path.join({ tmp, "diagram.svg" })
        write_file(input, source)

        local args = {
            "FONTCONFIG_FILE=" .. fonts_conf, "mmdc", "--quiet",
            "--input", input, "--output", output,
            "--backgroundColor", "transparent", "--svgId", svg_id,
        }
        if config_text then
            table.insert(args, "--configFile")
            table.insert(args, config)
        end
        pandoc.pipe("env", args, "")
        return read_file(output)
    end)

    system.make_directory(cache_dir, true)
    write_file(cached, svg)
    return svg
end

local function render_block(block)
    if failed or not block.classes:includes("mermaid") then
        return nil
    end

    count = count + 1
    local id = "mermaid-" .. count
    local ok, light, dark = pcall(function()
        return render(block.text, "light", id .. "-light"), render(block.text, "dark", id .. "-dark")
    end)
    if not ok then
        -- Leave the source visible rather than failing the whole document
        io.stderr:write("mdviewp: could not render mermaid diagram (is mermaid-cli installed?)\n")
        io.stderr:write(tostring(light) .. "\n")
        failed = true
        return nil
    end

    local html = string.format(
        '<figure class="mermaid-diagram"><div class="mermaid-light">%s</div>'
            .. '<div class="mermaid-dark">%s</div></figure>',
        light, dark
    )
    if count == 1 then
        html = STYLE .. html
    end
    return pandoc.RawBlock("html", html)
end

return {
    {
        Meta = function(meta)
            if meta["mdviewp-theme"] then
                theme = pandoc.utils.stringify(meta["mdviewp-theme"])
            end
        end,
    },
    { CodeBlock = render_block },
}
