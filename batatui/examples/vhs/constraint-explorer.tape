# From the repository root, run blood build && vhs examples/vhs/constraint-explorer.tape
Output "examples/constraint-explorer.gif"
Set Shell "bash"
Set Theme {"background":"#14090e","foreground":"#ffeee2","cursor":"#ff6375"}
Set FontFamily "DejaVu Sans Mono"
Set FontSize 13
Set Width 800
Set Height 480
Set Padding 8
Set Framerate 10
Hide
Type@1ms "./batatui app constraint-explorer"
Enter
Sleep 1s
Show

Sleep 700ms
Type "1"
Sleep 600ms
Right
Type "4"
Sleep 600ms
Up@120ms 5
Right
Type "6"
Sleep 600ms
Type@250ms "++++"
Sleep 700ms
Type@250ms "----"
Sleep 500ms

Hide
Type "q"
