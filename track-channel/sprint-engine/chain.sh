#!/bin/bash
cd "$(dirname "$0")"
./runb3.sh bs2/frames2.json frb2 && echo V2DONE > chain_v2.flag
./runb3.sh v3/frames3.json frb3 && echo V3DONE > chain_v3.flag
./runb3.sh v4/frames4.json frb4 && echo V4DONE > chain_v4.flag
