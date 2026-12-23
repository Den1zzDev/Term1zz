# Build with blood build, then run vhs examples/vhs/demo2-social.tape from the repo root.
Output "examples/vhs/demo2-social.gif"
Set Shell "bash"
Set Theme {"background":"#14090e","foreground":"#ffeee2","cursor":"#ff6375"}
Set FontFamily "DejaVu Sans Mono"
Set FontSize 22
Set Width 1280
Set Height 640
Set Padding 60
Set Framerate 10
Hide
Type@1ms "./batatui app demo2"
Enter
Sleep 1s
Show

# About
Sleep 200ms
Sleep 2s
Down
Sleep 500ms
Down
Sleep 800ms

# Midnight supper. Finish on the garlic.
Tab
Sleep 500ms
Sleep 1300ms
Down@200ms 10
Sleep 1700ms

# Read the invitation, the mirror bug and the Count's reply.
Tab
Sleep 400ms
Sleep 1800ms
Down
Sleep 1800ms
Down
Sleep 2400ms
Down
Sleep 1800ms
Down
Sleep 2300ms

# Trace the route from Whitby to Bran Castle.
Tab
Sleep 800ms
Down@140ms 28
Sleep 400ms
Sleep 1200ms

# Halloween in Transylvania.
Tab
Sleep 1s
Down@90ms 34
Sleep 400ms
Sleep 2200ms
Hide
Type "q"
