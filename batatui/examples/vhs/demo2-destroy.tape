# Build with blood build, then run vhs examples/vhs/demo2-destroy.tape from the repo root.
Output "examples/vhs/demo2-destroy.gif"
Set Shell "bash"
Set Theme {"background":"#14090e","foreground":"#ffeee2","cursor":"#ff6375"}
Set FontFamily "DejaVu Sans Mono"
Set FontSize 22
Set Width 1160
Set Height 480
Set Padding 0
Set Framerate 10
Hide
Type@1ms "./batatui app demo2"
Enter
Sleep 1s
Show

Type "d"
Sleep 20s
Hide
Type "q"
