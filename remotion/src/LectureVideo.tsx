import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Img,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import timeline from './timeline.json';

// 部品はすべてファイルのトップレベルで定義する（中で定義すると描き直しのたびに作り直される）

type Sub = {text: string; start: number; end: number};
type Screen = {image: string; start: number};
type Slide = {
  slide: number;
  title: string;
  points: string[];
  audio: string;
  start: number;
  duration: number;
  screens: Screen[];
  subtitles: Sub[];
};

const COLORS = {
  bg: '#ffffff',
  text: '#1f2a44',
  accent: '#2f6fde',
  subBg: 'rgba(31, 42, 68, 0.88)',
};

const FONT =
  '"Hiragino Sans", "Hiragino Kaku Gothic ProN", "Noto Sans JP", "Yu Gothic", sans-serif';

const FADE_FRAMES = 8;

const ScreenImage: React.FC<{src: string; from: number; fps: number}> = ({src, from, fps}) => {
  const frame = useCurrentFrame();
  const local = frame - Math.round(from * fps);
  const opacity = interpolate(local, [0, FADE_FRAMES], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  return (
    <AbsoluteFill style={{opacity}}>
      <Img
        src={staticFile(src)}
        style={{width: '100%', height: '100%', objectFit: 'contain'}}
      />
    </AbsoluteFill>
  );
};

const TextCard: React.FC<{title: string; points: string[]}> = ({title, points}) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, FADE_FRAMES], [0, 1], {
    extrapolateRight: 'clamp',
  });
  return (
    <AbsoluteFill
      style={{
        opacity,
        padding: '110px 160px',
        fontFamily: FONT,
        color: COLORS.text,
      }}
    >
      <div
        style={{
          fontSize: 76,
          fontWeight: 800,
          borderLeft: `14px solid ${COLORS.accent}`,
          paddingLeft: 36,
        }}
      >
        {title}
      </div>
      <div style={{marginTop: 70}}>
        {points.map((p, i) => (
          <div
            key={i}
            style={{
              fontSize: 54,
              margin: '26px 0',
              display: 'flex',
              alignItems: 'center',
            }}
          >
            <span
              style={{
                width: 22,
                height: 22,
                borderRadius: 11,
                background: COLORS.accent,
                marginRight: 30,
                display: 'inline-block',
              }}
            />
            {p}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

const Subtitle: React.FC<{subs: Sub[]; fps: number}> = ({subs, fps}) => {
  const frame = useCurrentFrame();
  const t = frame / fps;
  const cur = subs.find((s) => t >= s.start && t < s.end);
  if (!cur) return null;
  const local = frame - Math.round(cur.start * fps);
  const opacity = interpolate(local, [0, 3], [0, 1], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center'}}>
      <div
        style={{
          opacity,
          marginBottom: 48,
          padding: '14px 40px',
          background: COLORS.subBg,
          color: '#ffffff',
          fontFamily: FONT,
          fontSize: 50,
          fontWeight: 700,
          borderRadius: 12,
          whiteSpace: 'nowrap',
          maxWidth: '92%',
          overflow: 'hidden',
        }}
      >
        {cur.text}
      </div>
    </AbsoluteFill>
  );
};

const SlideView: React.FC<{s: Slide; fps: number}> = ({s, fps}) => {
  return (
    <AbsoluteFill style={{background: COLORS.bg}}>
      <Audio src={staticFile(s.audio)} />
      {s.screens.length === 0 ? (
        <TextCard title={s.title} points={s.points} />
      ) : (
        s.screens.map((sc, i) => {
          const next = s.screens[i + 1];
          const from = Math.round(sc.start * fps);
          const until = next ? Math.round(next.start * fps) : Math.ceil(s.duration * fps);
          return (
            <Sequence key={i} from={from} durationInFrames={Math.max(1, until - from + FADE_FRAMES)}>
              <ScreenImage src={sc.image} from={0} fps={fps} />
            </Sequence>
          );
        })
      )}
      <Subtitle subs={s.subtitles} fps={fps} />
    </AbsoluteFill>
  );
};

export const LectureVideo: React.FC = () => {
  const {fps} = useVideoConfig();
  const slides = timeline.slides as Slide[];
  return (
    <AbsoluteFill style={{background: COLORS.bg}}>
      {slides.map((s) => (
        <Sequence
          key={s.slide}
          from={Math.round(s.start * fps)}
          durationInFrames={Math.max(1, Math.ceil(s.duration * fps))}
        >
          <SlideView s={s} fps={fps} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
