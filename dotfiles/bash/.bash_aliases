#! /usr/bin/bash
#
# Bash Aliases
#

# enable color support of ls and also add handy aliases
if [ -x /usr/bin/dircolors ]; then
    test -r ~/.dircolors && eval "$(dircolors -b ~/.dircolors)" || eval "$(dircolors -b)"
    alias ls='ls --color=auto'
    #alias dir='dir --color=auto'
    #alias vdir='vdir --color=auto'

    alias grep='grep --color=auto'
    alias fgrep='fgrep --color=auto'
    alias egrep='egrep --color=auto'
fi

# Adding this allows us to use aliases with sudo, see: https://askubuntu.com/a/22043
alias sudo='sudo '

# colored GCC warnings and errors
export GCC_COLORS='error=01;31:warning=01;35:note=01;36:caret=01;32:locus=01:quote=01'

# some more ls aliases
alias ll='ls -alF'
alias la='ls -A'
alias l='ls -CF'

# Search hidden files with rg by default
alias rg='rg --hidden'

# Make an archived copy with rsync, showing progress and allowing resuming
alias rcopy='rsync -aAxuh --info=progress2'

# Make new SSH keys - use Curve 25519 with 100 rounds, no comment
alias ssh-newkey='ssh-keygen -t ed25519 -o -a 100 -C ""'
alias ,ssh-newkey=ssh-newkey

# Allow to set clipboard from command line
if xhost >& /dev/null; then
    alias setclip="xclip -selection c"
    alias getclip="xclip -selection c -o"
else
    # If no X display exists, create a file-based pseudo-clipboard
    _CLIPBOARD_DIR="/tmp/clipboard.Y8GUp42BMR"
    _get_clipboard_file() {
        clipboard_path="${_CLIPBOARD_DIR}/clipboard"
        if [[ ! -f "$clipboard_path" ]]; then
            mkdir -p "$_CLIPBOARD_DIR"
            touch "${clipboard_path}"
        fi
        echo "${clipboard_path}"
    }

    unalias setclip 2>/dev/null
    setclip() {
        cat > $(_get_clipboard_file)
    }

    unalias getclip 2>/dev/null
    getclip() {
        cat $(_get_clipboard_file)
    }
fi
alias ,setclip="setclip"
alias ,getclip="getclip"
alias psetclip='tee >(setclip)'  # Set clip and also print
alias pgetclip='getclip | tee /dev/stderr'  # Get clip and also print to stderr
alias ,psetclip='psetclip'
alias ,pgetclip='pgetclip'

# Update all aurman packages without confirmation
alias aurman-update="aurman --sync --refresh --sysupgrade --noconfirm --noedit"
alias ,aurman-update="aurman-update"

# Update all paru packages without confirmation
alias paru-update="paru --sync --refresh --sysupgrade --noconfirm --skipreview"
alias ,paru-update="paru-update"

# Copy the full path of a directory to the clipboard
copypath() {
    readlink -m ${1:-.} | head -c -1 | setclip
}
alias ,copypath="copypath"

# Change directory to a newly created directory
mkcd() {
    if [[ $# -eq 0 ]]; then
        desired_dir=$(mktemp -d)
    elif [[ $# -ne 1 ]]; then
        echo "Pass only 0 or 1 argument to mkcd."
        return 2
    else
        desired_dir="$1"
        mkdir -p "$desired_dir"
    fi

    cd "$desired_dir"
}
alias ,mkcd="mkcd"

# Copy a date (defaults to the current date) to the clipboard, in RFC-3339 format.
copydate() {
    if [[ $# -eq 0 ]]; then
        formatted_date=$(date --rfc-3339='seconds')
    elif [[ $# -eq 1 ]]; then
        formatted_date=$(date --rfc-3339='seconds' --date="$1")
    else
        echo "Too many arguments specified to copydate, use is copydate [date]"
        return 2
    fi

    echo "$formatted_date" | setclip
}
alias ,copydate="copydate"

# Keep the first n(default to 1) lines and pass the rest through grep
grepn () {
    num_lines=1

    # Parse flags to extract -n
    if [[ "$1" =~ -n(=.+)? ]]; then
        if [[ "$1" == *=* ]]; then
            num_lines="${1#*=}"
        else
            shift
            num_lines=$1
        fi
        if [[ ! $num_lines =~ [0-9]+ ]]; then
            echo "Invalid number of lines: ${num_lines}";
            return -1
        fi
        shift
    fi

    for (( i=0; i < num_lines; i++ )); do
        IFS= read -r line
        printf '%s\n' "$line"
    done
    grep "$@"
}
alias ,grepn="grepn"

# Connect a SOCKS proxy
# TODO: Allow passing through the -D option
alias connect_socks="ssh -D 1080 -fnN"
alias ,connect_socks="connect_socks"

# Aliases for longer scripts
alias ,git-walk-diffs="git-walk-diffs"
alias ,cin-rename="cin-rename"
alias ,mdviewp="mdviewp"
alias ,mdviewpc="mdviewp --copy"

# Install an optimized python with pyenv
python_opts="--enable-shared --enable-optimizations "
python_opts+="--with-computed-gotos --with-lto "
python_opts+="--enable-ipv6 --enable-loadable-sqlite-extensions "

# Activate a virtual environment
venv-activate() {
    if [[ $# -eq 1 ]]; then
        source "${1}/bin/activate"
    else
        echo "Must specify exactly one virtual env directory."
    fi
}
alias ,venv-activate="venv-activate"

function auto-orient() {
    # Automatically re-orient a photo based on its exif data
    #
    # Requires exiftool and imagemagick


    local inplace=""
    local quiet=""
    local strict=""
    local OPTIND

    while getopts iqs flag
    do
        case "${flag}" in
            i) inplace=true;;
            q) quiet=true;;
            s) strict=true;;
        esac
    done

    shift $((OPTIND-1))

    if [[ ! -z "$inplace" ]]; then
        if [[ $# -ne 1 ]]; then
            echo "Must specify exactly one photo when replacing in place."
            return 1
        else
            local output_location="$1"
        fi
    elif [[ -z "$inplace" ]]; then
        if [[ $# -ne 2 ]]; then
            echo "Must specify one input and one output photo."
            return 1
        else
            local output_location="$2"
        fi

    fi

    local photo_location="$1"
    if [[ -z "$(exiftool $1 | grep -E 'Orientation.*Rotate')" ]]; then
        if [[ -z "$quiet" ]]; then
            echo "Photo already oriented correctly: ${photo_location}."
        fi

        if [[ ! -z "$strict" ]]; then
            return 1
        else
            return 0
        fi
    fi

    convert "$photo_location" -auto-orient "$output_location"
}
alias ,auto-orient="auto-orient"

function multi-auto-orient () {
    # Automatically orient multiple image files
    #
    # Requires fd, plus all requirements of auto-orient
    local output=""
    local flags=""
    local glob=""
    local OPTIND

    while getopts o:g: flag; do
        case "${flag}" in
            g) glob="${OPTARG}";;
            o) output="${OPTARG}";;
        esac
    done

    if [[ -z "$glob" ]]; then
        echo "Must specify glob."
        return 1
    fi

    fd --glob "$glob" . | while read file; do
        if [[ ! -z "$output" ]]; then
            local extension="${file##*.}"
            local filename="${file%.*}"
            auto-orient "$file" "${filename}${output}.${extension}"
        else
            auto-orient "-i" "$file"
        fi
    done
}
alias ,multi-auto-orient="multi-auto-orient"

function yt-download () {
  # Download youtube videos with embedded metadata and thumbnails
  # Default to something around 720p, mp4s
  url="$1"
  shift
  yt-dlp "$url" -S "ext,res:720" --embed-subs --add-metadata --embed-thumbnail "$@"
}
alias ,yt-download="yt-download"

get_ia_link() {
    local url="$1"

    # Normalize URL: strip http:// or https:// and add https://
    url="${url#http://}"
    url="${url#https://}"
    url="https://${url}"

    # Query the Wayback Machine API
    local response=$(curl -s "https://archive.org/wayback/available?url=${url}")

    # Extract and display the snapshot URL
    echo "$response" | jq -r '.archived_snapshots.closest.url // "No snapshot found"'
}

alias ,get_ia_link="get_ia_link"

# Source the "local" version
if [ -e ${HOME}/.bash_aliases.local ]; then
    source ${HOME}/.bash_aliases.local
fi

python_opts+="${LOCAL_PYTHON_COMPILE_OPTIONS} "
if ! alias pyenv-opt-install >/dev/null 2>&1; then
    alias pyenv-opt-install="env PYTHON_CONFIGURE_OPTS=\"${python_opts}\" pyenv install -v"
    alias ,pyenv-opt-install="pyenv-opt-install"
fi

if ! alias pyenv-opt-install-latest >/dev/null 2>&1; then
    alias pyenv-opt-install-latest="env PYTHON_CONFIGURE_OPTS=\"${python_opts}\" pyenv install-latest -v"
    alias ,pyenv-opt-install-latest="pyenv-opt-install-latest"
fi
