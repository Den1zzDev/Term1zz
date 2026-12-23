use ratatui::{Terminal, backend::TestBackend};
use std::io::{BufWriter, Write};
use std::time::Instant;

#[allow(unused)]
mod examples {
    include!("examples.rs");
}

fn dump(buffer: &ratatui::buffer::Buffer) {
    let mut out = BufWriter::new(std::io::stdout().lock());
    for cell in &buffer.content {
        writeln!(
            out,
            "{}\t{:?}\t{:?}\t{}\t{:?}",
            cell.symbol(),
            cell.fg,
            cell.bg,
            cell.modifier.bits(),
            cell.underline_color
        )
        .unwrap();
    }
}

fn main() {
    let args: Vec<_> = std::env::args().collect();
    let w = args[2].parse().unwrap();
    let h = args[3].parse().unwrap();
    let frames: usize = args[4].parse().unwrap();
    let warmup: usize = args[5].parse().unwrap();
    let check = args[6] == "check";
    let mut terminal = Terminal::new(TestBackend::new(w, h)).unwrap();
    let mut start = Instant::now();
    for i in 0..frames + warmup {
        if i == warmup {
            start = Instant::now();
        }
        let frame = terminal
            .draw(|f| match args[1].as_str() {
                "blank" => (),
                "label" => f.render_widget("Frame A", f.area()),
                name => examples::draw(name, f, i),
            })
            .unwrap();
        if check {
            dump(frame.buffer);
        } else if i + 1 == frames + warmup {
            let elapsed = start.elapsed();
            println!("{}", elapsed.as_nanos());
            dump(frame.buffer);
        }
    }
}
