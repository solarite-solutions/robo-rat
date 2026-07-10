#!/bin/bash

# Click USB in djay Pro then close it

open -a "djay Pro"
cliclick w:3777

cliclick c:163,506
osascript -e 'quit app "djay Pro"'

# Clear temp and proc folders
find "$HOME/Desktop/temp" -mindepth 1 -delete 2>/dev/null
find "$HOME/Desktop/proc" -mindepth 1 -delete 2>/dev/null

# Empty trash
rm -rf ~/.Trash/* /Volumes/djs_stick/.Trashes/*
