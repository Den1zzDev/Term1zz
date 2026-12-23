"""Build a test-only Rust driver for the tagged application renderers."""
import re
import shutil
import subprocess
from reference import ROOT, WORK, ORACLE

APPS = WORK / 'original/examples/apps'
DRIVER = WORK / 'app-reference'
BINARY = ORACLE.with_name('app-reference')
CALLS = {
    'async-github': 'App::default().render(f)',
    'tracing': 'render(f,&[])',
    'inline': 'let mut d=downloads();for i in 0..4 {d.next(i);}render(f,&d)',
    'hyperlink': 'let text=Line::from(vec!["Example ".into(),"hyperlink".blue()]);f.render_widget(&Hyperlink::new(text,"https://example.com"),f.area())',
    'demo': 'let mut a=app::App::new("Batatui Demo",true);a.tabs.index=n%3;a.sparkline.points=(0..300).map(|i|(i*i*17+i*23+31)%101%100).collect();ui::render(f,&mut a)',
    'demo2': 'app::capture(f,n)',
    'mouse-drawing': 'MouseDrawingApp::default().render(f)',
    'table': 'let mut a=App::new();for _ in 0..n {a.next_row()}a.render(f)',
    'volatility-surface': 'App::new().render(f)',
    'minimal': 'f.render_widget("Hello World!",f.area())',
    'hello-world': 'render(f)',
    'popup': 'render(f,n!=0)',
    'panic': 'render(f,if n==0 { &PanicHandlerState::Enabled } else { &PanicHandlerState::Disabled })',
    'custom-widget': 'let mut s=[State::Normal;3]; s[n%3]=State::Selected; render(f,s)',
    'advanced-widget-impl': 'f.render_widget(&mut App::default(),f.area())',
    'widget-ref-container': 'render(f)',
    'user-input': 'App::new().render(f)',
    'input-form': 'App::default().render(f)',
    'todo-list': 'let mut app=App::default();if n>0 {app.todo_list.state.select(Some(n-1))} f.render_widget(&mut app,f.area())',
    'modifiers': 'render(f)',
    'color-explorer': 'render(f)',
    'calendar-explorer': 'render(f,StyledCalendar::Default,OffsetDateTime::now_utc().date())',
    'release-header': 'render(f)',
    'scrollbar': 'App::default().render(f)',
    'weather': 'render(f,&(0..24).map(|i|50+((i*17+7)%40) as u8).collect::<Vec<_>>())',
    'gauge': 'let mut a=App::default();a.start();for _ in 0..n {a.update(f.area().width)} f.render_widget(&a,f.area())',
    'canvas': 'let mut a=App::new();for _ in 0..n {a.on_tick()} a.render(f)',
    'chart': 'let mut a=App::new();for _ in 0..n {a.on_tick()} a.render(f)',
    'constraints': 'let mut a=App::default();for _ in 0..n {a.next()} a.update_max_scroll_offset();f.render_widget(a,f.area())',
    'flex': 'let mut a=App::new();for _ in 0..n {a.next()} f.render_widget(a,f.area())',
    'constraint-explorer': 'let mut a=App::default();a.insert_test_defaults();f.render_widget(&a,f.area())',
    'colors-rgb': 'f.render_widget(&mut App::default(),f.area())',
}

def castle_fixtures(tabs):
    """Feed the same Halloween samples to the tagged Rust widgets."""
    data = (ROOT / 'src/apps/demo2_data.blood').read_text()

    def rows(name):
        return data.split(f'priv fn {name}()', 1)[1].split('    [\n', 1)[1].split('    ]', 1)[0]

    def records(name, kind, fields):
        for line in rows(name).strip().splitlines():
            values = re.findall(r'"(?:\\.|[^"\\])*"', line)
            props = ', '.join(f'{key}: {value}' for key, value in zip(fields, values, strict=True))
            yield f'{kind} {{ {props} }},'

    def fixture(src, name, values):
        start = src.index('= &[', src.index('const ' + name + ':')) + 4
        return src[:start] + '\n' + values + src[src.index('];', start):]

    recipe = tabs / 'recipe.rs'
    src = fixture(recipe.read_text(), 'RECIPE', rows('recipe_steps'))
    src = fixture(src, 'INGREDIENTS', '\n'.join(records('ingredients', 'Ingredient', ['quantity', 'name'])))
    recipe.write_text(src.replace('Ratatouille Recipe', "The Count's Blood Pudding"))
    email = tabs / 'email.rs'
    messages = records('mailbox', 'Email', ['from', 'subject', 'body'])
    email.write_text(fixture(email.read_text(), 'EMAILS', '\n'.join(messages)))

    route = tabs / 'traceroute.rs'
    hops = rows('route_hops').replace('("', 'Hop::new("').replace('point(', '(')
    src = fixture(route.read_text(), 'HOPS', hops)
    route.write_text(src.replace('bad.horse', 'castle.dracula').replace('"Ping"', '"Pulse"')
        .replace('[112.0, 155.0]', '[-10.0, 33.0]').replace('[-46.0, -11.0]', '[36.0, 59.0]')
        .replace('context.draw(&map);', '''context.draw(&map);
            for (prev, next) in HOPS.iter().tuple_windows().take(selected_row) {
                context.draw(&canvas::Line::new(prev.location.0, prev.location.1,
                    next.location.0, next.location.1, ratatui::style::Color::Red));
            }'''))

    weather = tabs / 'weather.rs'
    src = weather.read_text().replace('use time::OffsetDateTime;', 'use ratatui::{text::Line, style::Stylize};')
    src = src.replace('let date = OffsetDateTime::now_utc().date();', '''
        let date = time::Date::from_calendar_date(2026, time::Month::October, 31).unwrap();
        let mut events = CalendarEventStore::default();
        events.add(date, Style::new().bold());''').replace('CalendarEventStore::today(Style::new().red().bold())', 'events')
    src = src.replace('let tab_layout =', '''
        let title = Rect::new(area.x, area.y - 1, area.width, 1);
        Line::from("Bran Castle, Transylvania".bold()).centered().render(title, buf);
        let tab_layout =''')
    src = src.replace('let charts_layout = Layout::vertical([Constraint::Length(29),', '''
        let [charts, sky] = charts.layout(&Layout::horizontal([Constraint::Length(29), Constraint::Min(0)]));
        let sky = sky.centered(Constraint::Length(20), Constraint::Length(10));
        let art = [''' + rows('night_sky') + '''];
        for (i, row) in sky.rows().enumerate() {
            let line = if i == 6 { Line::from(art[i].bold()) } else { Line::from(art[i]) };
            line.centered().render(row, buf);
        }
        let charts_layout = Layout::vertical([Constraint::Length(14),''')
    for day, temp in zip('Sat Sun Mon Tue Wed Thu Fri'.split(), [8, 6, 9, 13, 11, 7, 5]):
        src = re.sub(rf'\("{day}", \d+\)', f'("{day}", {temp})', src)
    for season, cover in zip(['Winter', 'Spring', 'Summer', 'Fall'], [85, 56, 42, 73]):
        src = re.sub(rf'"{season} [\d-]+"\)\s*.value\(\d+\)', f'"{season} {cover}%").value({cover})', src)
    weather.write_text(src.replace('"GPU"', '"Cloud cover"').replace('{value}°', '{value:2}°')
        .replace('Downloading: ', 'Chance of bats  ').replace('Download Complete!', '100% chance of bats!'))


def build_driver():
    (DRIVER/'src').mkdir(exist_ok=True,parents=True)
    (DRIVER/'Cargo.toml').write_text("""[package]
name = "app-reference"
version = "0.1.0"
edition = "2024"
[dependencies]
ratatui = { path = "../original/ratatui", features = ["unstable-widget-ref"] }
color-eyre = "0.6"
crossterm = "0.29"
time = {version = "0.3", features=["local-offset"]}
itertools = "0.14"
strum = {version="0.28",features=["derive"]}
serde = {version="1",features=["derive"]}
serde_json = "1"
rand = "0.10"
palette = "0.7"
rand_chacha = "0.10"
indoc = "2"
unicode-width = "0.2"
line_drawing = "1"
colorgrad = {version="0.8",features=["preset"]}
[profile.dev]
debug = 0
""")
    modules,arms=[],[]
    for name,call in CALLS.items():
        src=(APPS/name/'src/main.rs').read_text()
        src=re.sub(r'^\s*#!\[.*?\]\s*$', '', src, flags=re.M)
        if name in {"advanced-widget-impl", "todo-list", "gauge", "async-github"}:
            src = src.replace("Ratatui", "Batatui").replace("with Rust", "with Blood")
        mod=name.replace('-','_')
        # Keep the original render methods, removing transport and logging dependencies.
        if name == 'async-github':
            src = (src[src.index('use std::sync'):src.index('use std::time')]
                   + src[src.index('use ratatui::buffer'):src.index('use tokio_stream')]
                   + src[src.index('#[derive(Debug, Default)]'):src.index('impl App {')]
                   + 'impl App {' + src[src.index('    fn render(&self'):src.index('    fn handle_event')] + '}'
                   + src[src.index('/// A widget'):src.index('impl PullRequestListWidget {')]
                   + src[src.index('impl Widget for &PullRequestListWidget'):])
        if name == 'tracing':
            src = ('use crossterm::event::Event; use ratatui::{Frame,widgets::{Block,Paragraph}};'
                   + src[src.index('fn render('):src.index('/// Initialize the tracing')])
            src = re.sub(r'    trace!\(.*?\);', '', src)
        if name == 'inline':
            src = src.replace('download.started_at.elapsed().as_millis()', '0')
        if name == 'table':
            # Exercise the original table with repeatable contact data.
            fixture = r"""fn generate_fake_names() -> Vec<Data> {
    let first = ["Ada","Amari","Anya","Bao","Caleb","Dara","Eli","Farah","Grace","Hector","Inez","Jamal","Jo","Kai","Lucy","Mika","Nadia","Oscar","Ravi","Zoe"];
    let last = ["Hale","Silva","Martin","Jones","Wu","Kim","Rios","Thomas","Blake","Patel"];
    let street = ["Oak Street","Elm Avenue","Baker Street","Lake Drive","Church Road"];
    let city = ["Albany, NY 12201","Austin, TX 78701","Portland, OR 97201","Boise, ID 83701","Madison, WI 53703"];
    (0..20).map(|i|{
        let f=first[i];
        let l=last[(i*7)%10];
        Data {name:format!("{f} {l}"), email:format!("{f}.{l}@example.org"),
              address:format!("{} {}\n{}",10+i*173%900,street[i%5],city[i*3%5])}
    }).collect()
}"""
            src=re.sub(r'fn generate_fake_names\(\) -> Vec<Data> \{.*?\n\}',lambda _:fixture,src,flags=re.S)
        if name in ['demo','demo2','volatility-surface']:
            dest=DRIVER/'src'/mod
            shutil.copytree(APPS/name/'src',dest,dirs_exist_ok=True)
            for path in dest.rglob('*.rs'):
                path.write_text(path.read_text().replace("crate::",f"crate::{mod}::"))
            if name=='volatility-surface':
                # Set a known midpoint for the random noise, leaving the model and renderer intact.
                vol=dest/'volatility.rs'
                vol.write_text(vol.read_text().replace('rng.random::<f64>()', '0.5_f64'))
                src += '''
pub fn palette_samples(){
    let mut p=display::Palette::Plasma;
    for _ in 0..6 {
        let levels=(0..20).map(|i|i as f64/20.0*0.7+0.3)
            .chain((0..=12).map(|i|i as f64/12.0*0.7+0.3))
            .chain([0.9]);
        for level in levels {
            if let ratatui::style::Color::Rgb(r,g,b)=p.get_color(level){
                println!("0x{r:02x}{g:02x}{b:02x}");
            }
        }
        p=p.next();
    }
}'''
            if name=='demo':
                src="mod app;mod ui;"
            if name=='demo2':
                castle_fixtures(dest / "tabs")
                # Compare the same title, tabs and emphasis with the original layouts.
                path = dest / 'app.rs'
                path.write_text(path.read_text()
                    .replace('Self::About => String::new()', 'Self::About => " About ".into()')
                    .replace('Span::styled("Ratatui", THEME.app_title)',
                             'Line::from(vec![Span::styled(" Batatui ", THEME.app_title), Span::raw(" /  Blood")])'))
                theme = dest / 'theme.rs'
                theme.write_text(theme.read_text()
                    .replace('.add_modifier(Modifier::REVERSED)', '', 1)
                    .replace('key: Style::new()', 'key: Style::new().add_modifier(Modifier::BOLD)'))
                with (dest/'app.rs').open('a') as f:
                    f.write("""
pub fn capture(f:&mut Frame,n:usize) {
    let mut a=App::default();
    for _ in 0..n {a.next_tab()}
    let row:usize=std::env::args().nth(5).unwrap().parse().unwrap();
    for _ in 0..row {a.next()}
    a.render(f);
}""")
            (dest/'mod.rs').write_text(src+f'\npub fn draw(f:&mut ratatui::Frame,n:usize){{{call};}}\n')
            modules.append(f'mod {mod};')
            arms.append(f'"{name}"=>{mod}::draw(f,n),')
            continue
        modules.append(f'mod {mod} {{\n{src}\npub fn draw(f:&mut ratatui::Frame,n:usize){{{call};}}\n}}')
        arms.append(f'"{name}"=>{mod}::draw(f,n),')
    (DRIVER/'src/main.rs').write_text('#![allow(unused)]\n'+'\n'.join(modules)+"""
fn main(){
    let a:Vec<_>=std::env::args().collect();
    if a[1]=="palette-samples" { volatility_surface::palette_samples(); return; }
    let mut t=ratatui::Terminal::new(ratatui::backend::TestBackend::new(
        a[2].parse().unwrap(),a[3].parse().unwrap())).unwrap();
    let n:usize=a[4].parse().unwrap();
    let frame=t.draw(|f|match a[1].as_str(){
"""+'\n'.join(arms)+"""
        _=>panic!()
    }).unwrap();
    for c in &frame.buffer.content {
        println!("{}\\t{:?}\\t{:?}\\t{}\\t{:?}", c.symbol(),c.fg,c.bg,c.modifier.bits(),c.underline_color);
    }
}
""")
    subprocess.run(['cargo','build','--quiet','--target-dir',ORACLE.parents[1]],cwd=DRIVER,check=True)

if __name__ == '__main__':
    build_driver()
