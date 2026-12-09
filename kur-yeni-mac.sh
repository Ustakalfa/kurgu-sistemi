#!/usr/bin/env zsh
set -eu
repo_url='https://github.com/Ustakalfa/kurgu-sistemi.git'
hedef="$HOME/github-repolar/kurgu-sistemi"
if ! command -v brew >/dev/null; then
 print -u2 'Önce Xcode Command Line Tools ve Homebrew kurun: https://brew.sh/'
 exit 1
fi
brew install git gh
if [[ ! -d "$hedef" ]]; then
 mkdir -p "${hedef:h}"
 git clone --recursive "$repo_url" "$hedef"
fi
cd "$hedef"
./kurulum.sh --hepsi --evet
print -n 'Ağır modelleri sırayla kurulsun mu? [e/H] '
read -r yanit
[[ "$yanit" == e || "$yanit" == E ]] && ./kurulum.sh --modeller --evet || true
