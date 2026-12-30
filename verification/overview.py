"""Make the public summary from the two tables produced by python verify.py."""
from pathlib import Path
import argparse
import csv
import io
from html import escape

BASE = Path(__file__).resolve().parent
LABELS = ['Cube', 'Scripted Cube', 'Cube-Diagonal', 'PushT', 'Demonstration', 'Controller']
TRIALS = [900, 900, 693, 1800, 900, 900]


def read_table(folder, filename):
    records = []
    for line in (folder / filename).read_text(encoding="utf-8").splitlines():
        if line.strip():
            records.append([field.strip(" $\\") for field in line.split("&")])
    if [r[0] for r in records] != LABELS:
        raise ValueError(f"Unexpected groups in {filename}")
    return records


def overview(folder):
    counts = read_table(folder, "factor-all.tex")
    gains = read_table(folder, "gains-all.tex")
    rows = []
    for total, row, gain in zip(TRIALS, counts, gains, strict=True):
        label, plain, state, actions, copy, both, difference, interval = row
        values = [int(x) for x in [plain, state, actions, copy, both]]
        plain, state, actions, copy, both = values
        assert all(0 <= v <= total for v in values)
        # Use success counts before rounding either command gain.
        effects = [actions-state, both-copy, (actions-state)-(both-copy)]
        summary = [label, total, *values]
        for num, reported, ci in zip(effects, [gain[1],gain[3],difference],
                                      [gain[2],gain[4],interval], strict=True):
            lo, hi = map(float, ci.strip("[]").split(","))
            assert abs(num * 100 / total - float(reported)) <= 0.00501
            assert lo <= float(reported) <= hi
            summary.extend([reported, f"{lo:.2f}", f"{hi:.2f}"])
        rows.append(summary)
    for i in range(1,7):
        assert rows[3][i] == rows[4][i] + rows[5][i]
    return rows


def tabulate(rows):
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(['group','trials_per_condition','plain','state_only','commands_only',
                     'copy_only','both', *[f"{contrast}_{stat}" for contrast in
                     ['gain_without_copy','gain_with_copy','difference'] for stat in
                     ['pp','lo95','hi95']]])
    writer.writerows(rows)
    return stream.getvalue()


def chart(rows):
    """The six estimates have paired 95% intervals. The last two split PushT."""
    blue, rust, ink, muted = '#00699f', '#ad430b', '#142e45', '#4b6376'
    elements = ['<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="565" '
                'viewBox="0 0 1060 565" role="img" aria-labelledby="title desc">',
                '<title id="title">Gain in planning success from showing commands to the verifier</title>',
                '<desc id="desc">The command gain is smaller with a noisy copy on all three Cube goal sets. '
                'On PushT the difference between gains is uncertain.</desc>',
                '<rect width="1060" height="565" fill="#ffffff"/>',
                '<g font-family="Arial, Helvetica, sans-serif">']
    def text(x, y, value, size=17, color=ink, bold=False, align='start'):
        elements.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" '
                        f'font-weight="{700 if bold else 400}" fill="{color}">{escape(value)}</text>')
    def line(x1, y1, x2, y2, color, w=1):
        elements.append(f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" '
                        f'stroke="{color}" stroke-width="{w}"/>')
    def mark(x, y, idx):
        if idx == 0:
            elements.append(f'<circle cx="{x:g}" cy="{y:g}" r="6" fill="{blue}"/>')
        else:
            elements.append(f'<rect x="{x-5.5:g}" y="{y-5.5:g}" width="11" height="11" fill="{rust}"/>')
    def scale(p):
        return 226 + (float(p) + 5)*12.6
    text(28,38,"What do the commands add?",25,ink,True)
    text(28,66,"Change in success after giving the verifier access to the proposed commands, in percentage points",17,muted)
    text(28,106,"Task and goals",17,muted,True)
    for i, label in enumerate(["No copy","With copy"]):
        x = (865, 1000)[i]
        mark(x-(84,106)[i],100,i)
        text(x,106,label,17,(blue,rust)[i],True,"end")
    for tick in range(-5, 36, 5):
        x = scale(tick)
        line(x,122,x,465,'#9babb7' if tick == 0 else '#e4e9ec',1.8 if tick == 0 else 1)
        text(x,106,str(tick).replace('-','−'),15,muted,False,'middle')
    line(28,121,1032,121,'#bccad3')
    labels = ['Cube','Scripted Cube','Cube-Diagonal','PushT, both goals','Demonstrations','Random controller']
    for index, row in enumerate(rows):
        y = 151+57*index
        text(28 if index < 4 else 45,y+6,labels[index],18 if index < 4 else 17,
             ink if index < 4 else muted,index < 4)
        for i, color in enumerate([blue,rust]):
            point, lo, hi = row[7+3*i:10+3*i]
            yy = y-8 if i == 0 else y+8
            line(scale(lo),yy,scale(hi),yy,color,2.6)
            for x in [scale(lo),scale(hi)]:
                line(x,yy-4,x,yy+4,color,1.7)
            mark(scale(point),yy,i)
            text((865,1000)[i],y+6,point.replace('-','−'),18,color,True,'end')
        line(28,y+28,1032,y+28,'#dee6eb')
    text(28,505,"The copy is a noisy version of the movement predicted by LeWorldModel. All verifiers receive the current state.",16,muted)
    text(28,532,"Paired 95% intervals over starts. The last two rows split the same PushT starts by goal. Penalty weight 0.25.",16,muted)
    return '\n'.join(elements + ['</g>', '</svg>', ''])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tables', type=Path, default=BASE / 'generated')
    parser.add_argument('--write', action='store_true', help="Update the two display files.")
    args = parser.parse_args()
    rows = overview(args.tables)
    for filename, body in [('command-gains.csv', tabulate(rows)), ('command-gains.svg', chart(rows))]:
        dest = BASE / filename
        if args.write:
            dest.write_bytes(body.encode("utf-8"))
        if dest.read_bytes() != body.encode("utf-8"):
            raise ValueError(f"Mismatch in {filename}")
    print('Command gains, counts, intervals and plot match the verified tables.')
