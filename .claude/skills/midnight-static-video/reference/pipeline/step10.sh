P=/tmp/claude-0/pack/Stick3D-Pack; L=$P/02-videos/shutdown-ep2; mkdir -p $L/chunks && cat > $L/render.sh <<'EOF'
#!/usr/bin/env bash
P=/tmp/claude-0/pack/Stick3D-Pack
cd /tmp/claude-0/gw/engine
for r in "0-2503" "2504-5007" "5008-7511" "7512-10014"; do
  [ -s $P/02-videos/shutdown-ep2/chunks/c_$r.mp4 ] && continue
  npx remotion render /tmp/claude-0/ai2bundle Shutdown2 $P/02-videos/shutdown-ep2/chunks/c_$r.mp4 --frames=$r --scale=1 --concurrency=4 --muted --timeout=180000 --log=error && echo "DONE $r"
done
echo ALLDONE
EOF
chmod +x $L/render.sh; cd /home/user/claude-todo-demo && ffmpeg -y -v error -i /tmp/claude-0/ai2thumbA.png -vf scale=1280:720 shutdown-ep2-thumbnail-A.png && ffmpeg -y -v error -i /tmp/claude-0/ai2thumbB.png -vf scale=1280:720 shutdown-ep2-thumbnail-B.png && echo ok