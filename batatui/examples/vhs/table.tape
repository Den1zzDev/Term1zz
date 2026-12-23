# From the repository root, run blood build && vhs examples/vhs/table.tape
Output "examples/table.gif"
Set Shell "bash"
Set Theme {"background":"#14090e","foreground":"#ffeee2","cursor":"#ff6375"}
Set FontFamily "DejaVu Sans Mono"
Set FontSize 14
Set Width 800
Set Height 480
Set Padding 8
Set Framerate 10
Hide
Type@1ms "./batatui app table"
Enter
Sleep 1s
Show

Sleep 700ms
Down@350ms 3
Right@400ms 2
Sleep 700ms
Type "L"
Down@350ms 3
Sleep 700ms
Left@300ms 2
Up@200ms 6
Sleep 600ms

Hide
Type "q"
