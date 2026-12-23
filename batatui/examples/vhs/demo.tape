# From the repository root, run blood build && vhs examples/vhs/demo.tape
Output "examples/demo.gif"
Set Shell "bash"
Set Theme {"background":"#14090e","foreground":"#ffeee2","cursor":"#ff6375"}
Set FontFamily "DejaVu Sans Mono"
Set FontSize 13
Set Width 1250
Set Height 750
Set Padding 8
Set Framerate 10
Hide
Type@1ms "./batatui app demo"
Enter
Sleep 1s
Show

Sleep 900ms
Down@350ms 4
Sleep 600ms
Right
Sleep 2s
Right
Sleep 1200ms
Right
Sleep 700ms

Hide
Type "q"
