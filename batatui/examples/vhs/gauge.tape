# From the repository root, run blood build && vhs examples/vhs/gauge.tape
Output "examples/gauge.gif"
Set Shell "bash"
Set Theme {"background":"#14090e","foreground":"#ffeee2","cursor":"#ff6375"}
Set FontFamily "DejaVu Sans Mono"
Set FontSize 14
Set Width 800
Set Height 480
Set Padding 8
Set Framerate 10
Hide
Type@1ms "./batatui app gauge"
Enter
Sleep 1s
Show

Sleep 400ms
Enter
Sleep 5500ms

Hide
Type "q"
