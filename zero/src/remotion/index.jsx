import React from 'react';
import {registerRoot, Composition, AbsoluteFill, useCurrentFrame, interpolate, spring, random, staticFile, delayRender, continueRender} from 'remotion';
import data from './data.json';

const SAFFRON = '#ff9933', CREAM = '#f6f3ec', GREEN = '#1ea046';
const font = {fontFamily: '"Bebas Neue"'};
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};
const bg = 'radial-gradient(ellipse at 50% 42%, #1b2348 0%, #0b0f1f 62%, #05070f 100%)';

const handle = delayRender('font');
new FontFace('Bebas Neue', `url(${staticFile('BebasNeue-Regular.ttf')})`).load().then((f) => { document.fonts.add(f); continueRender(handle); });

const Binary = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  const zeros = spring({frame: f - Math.round(data.zeros * 30) + 3, fps: 30, config: {damping: 13}});
  const computer = spring({frame: f - Math.round(data.computer * 30) + 3, fps: 30, config: {damping: 14}});
  return (
    <AbsoluteFill style={{background: bg}}>
      {Array.from({length: 40}).map((_, c) => (
        <div key={c} style={{position: 'absolute', left: c * 48 + 8, top: ((random(c) * 1400 + t * (160 + random(c + 99) * 260)) % 1500) - 420,
          fontFamily: 'monospace', fontSize: 34, lineHeight: '42px', color: '#5f7cff', opacity: 0.12 + random(c + 7) * 0.22, width: 30}}>
          {Array.from({length: 10}).map((__, r) => <div key={r}>{random(c * 31 + r + Math.floor(f / 6)) > 0.5 ? 1 : 0}</div>)}
        </div>
      ))}
      <div style={{...font, position: 'absolute', top: 90, width: '100%', textAlign: 'center', fontSize: 110, letterSpacing: 16, color: CREAM,
        opacity: interpolate(t, [data.today, data.today + 0.3], [0, 1], clamp)}}>TODAY, EVERY COMPUTER</div>
      <div style={{position: 'absolute', left: 560, top: 280, width: 800, height: 460, border: `12px solid ${CREAM}`, borderRadius: 34,
        background: '#0b0f1fee', transform: `scale(${computer})`, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        <div style={{...font, fontSize: 330, color: CREAM, transform: `scale(${zeros})`, letterSpacing: 40, paddingLeft: 40}}>
          <span style={{color: SAFFRON}}>0</span>1<span style={{color: SAFFRON}}>0</span>1
        </div>
      </div>
      <div style={{position: 'absolute', left: 470, top: 752, width: 980, height: 34, borderRadius: '6px 6px 40px 40px', background: CREAM, transform: `scaleX(${computer})`}} />
    </AbsoluteFill>
  );
};

export const EndCard = ({clean}) => {
  const f = useCurrentFrame();
  const t = f / 30;
  const ring = spring({frame: f - 3, fps: 30, config: {damping: 12}});
  const line = interpolate(t, [data.indiaWord - 0.1, data.indiaWord + 0.4], [0, 1], clamp);
  return (
    <AbsoluteFill style={{background: bg}}>
      <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{position: 'absolute'}}>
        <ellipse cx="960" cy="360" rx={170 * ring} ry={230 * ring} fill="none" stroke={SAFFRON} strokeWidth={78} />
      </svg>
      {clean ? null : (
        <>
          <div style={{...font, position: 'absolute', top: 640, width: '100%', textAlign: 'center', fontSize: 130, letterSpacing: 14, color: CREAM,
            opacity: interpolate(t, [data.idea - 0.1, data.idea + 0.25], [0, 1], clamp)}}>AN IDEA FROM INDIA</div>
          <div style={{position: 'absolute', top: 790, left: 560, width: 800 * line, height: 18, display: 'flex'}}>
            {[SAFFRON, CREAM, GREEN].map((c) => <div key={c} style={{flex: 1, background: c}} />)}
          </div>
        </>
      )}
    </AbsoluteFill>
  );
};

registerRoot(() => (
  <>
    <Composition id="Binary" component={Binary} durationInFrames={data.binaryFrames} fps={30} width={1920} height={1080} />
    <Composition id="End" component={EndCard} durationInFrames={data.endFrames} fps={30} width={1920} height={1080} defaultProps={{clean: false}} />
  </>
));
