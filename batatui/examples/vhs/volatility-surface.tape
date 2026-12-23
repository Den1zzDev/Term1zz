# From the repository root, run blood build && vhs examples/vhs/volatility-surface.tape
Output "examples/volatility-surface.gif"
Set Shell "bash"
Set Theme {"background":"#14090e","foreground":"#ffeee2","cursor":"#ff6375"}
Set FontFamily "DejaVu Sans Mono"
Set FontSize 14
Set Width 800
Set Height 480
Set Padding 8
Set Framerate 10
Hide
Type@1ms "./batatui app volatility-surface"
Enter
Sleep 600ms
# Freeze the model and zoom out so the whole mesh fits during rotation.
Type@50ms " xxxx"
Sleep 400ms
Show

Sleep 600ms
Right@200ms 4
Up@250ms 2
Sleep 400ms
Type "p"
Sleep 700ms
Left@200ms 4
Down@250ms 2
Sleep 400ms
Type " "
Sleep 700ms

Hide
Type "q"
