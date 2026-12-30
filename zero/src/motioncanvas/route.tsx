import {makeScene2D, Circle, Line, Txt, Rect} from '@motion-canvas/2d';
import {all, createRef, createSignal, easeInOutCubic, easeOutBack, waitFor, Vector2} from '@motion-canvas/core';
import data from './data.json';

const SAFFRON = '#ff9933', CREAM = '#f6f3ec', DIM = '#8e9bc4';
// Origin is the centre of a 1920x1080 frame. A diagram of the journey, not a map.
const stops = [
  {name: 'INDIA', year: '7TH CENTURY', p: new Vector2(620, 40)},
  {name: 'BAGHDAD', year: 'ABOUT 825', p: new Vector2(0, -90)},
  {name: 'EUROPE', year: '1202', p: new Vector2(-620, 40)},
];

export default makeScene2D(function* (view) {
  view.fill('#0b0f1f');
  view.add(<Txt text={'THE JOURNEY OF THE NUMERALS'} y={-390} fill={CREAM} fontFamily={'Bebas Neue'} fontSize={104} letterSpacing={10} />);
  view.add(<Line points={stops.map(s => s.p)} stroke={'#26305c'} lineWidth={10} lineDash={[22, 18]} />);
  const trail = createRef<Line>();
  view.add(<Line ref={trail} points={stops.map(s => s.p)} stroke={SAFFRON} lineWidth={12} end={0} />);
  const nodes = stops.map(() => createRef<Circle>());
  const labels = stops.map(() => createRef<Rect>());
  stops.forEach((s, i) => {
    view.add(<Circle ref={nodes[i]} position={s.p} size={70} fill={'#0b0f1f'} stroke={DIM} lineWidth={10} />);
    view.add(
      <Rect ref={labels[i]} x={s.p.x} y={s.p.y + 165} opacity={0} layout direction={'column'} alignItems={'center'} gap={4}>
        <Txt text={s.name} fill={CREAM} fontFamily={'Bebas Neue'} fontSize={110} />
        <Txt text={s.year} fill={SAFFRON} fontFamily={'Bebas Neue'} fontSize={54} letterSpacing={6} />
      </Rect>,
    );
  });
  // the ten digits travel along the path behind its head
  const head = createSignal(0);
  const pointAt = (u: number) => u < 0.5 ? Vector2.lerp(stops[0].p, stops[1].p, u * 2) : Vector2.lerp(stops[1].p, stops[2].p, u * 2 - 1);
  '1234567890'.split('').forEach((d, i) => {
    const u = () => Math.max(0, head() - i * 0.028);
    view.add(<Txt text={d} fill={d === '0' ? SAFFRON : CREAM} fontFamily={'Bebas Neue'} fontSize={d === '0' ? 96 : 62}
      position={() => pointAt(u()).addY(-85 - 16 * Math.sin(i + head() * 14))} opacity={() => (head() - i * 0.028 > 0 ? 1 : 0)} />);
  });

  function* light(i: number) {
    yield* all(nodes[i]().fill(SAFFRON, 0.25), nodes[i]().stroke(CREAM, 0.25), nodes[i]().size(100, 0.35, easeOutBack),
      labels[i]().opacity(1, 0.3));
  }
  const toBaghdad = data.baghdad, toEurope = data.europe;
  yield* waitFor(0.1);
  yield* light(0);
  const leg1 = toBaghdad - 0.45;
  yield* all(head(0.5, leg1, easeInOutCubic), trail().end(0.5, leg1, easeInOutCubic));
  yield* light(1);
  const leg2 = toEurope - toBaghdad - 0.35;
  yield* all(head(1, leg2, easeInOutCubic), trail().end(1, leg2, easeInOutCubic));
  yield* light(2);
  yield* waitFor(data.duration - toEurope - 0.35);
});
