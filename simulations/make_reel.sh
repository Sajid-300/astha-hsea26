#!/bin/bash
# Joins the simulation videos into one reel (same size, frame rate and codec, so no re-encoding).
cd "$(dirname "$0")/../videos"
ls [012][0-9]_*.mp4 | sed "s/^/file '/; s/$/'/" > list.txt
ffmpeg -loglevel error -y -f concat -safe 0 -i list.txt -c copy Astha_All_Simulations.mp4 && rm list.txt
echo done
