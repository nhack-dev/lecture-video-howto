import React from 'react';
import {Composition} from 'remotion';
import {LectureVideo} from './LectureVideo';
import timeline from './timeline.json';

export const RemotionRoot: React.FC = () => {
  const fps = timeline.fps;
  return (
    <Composition
      id="Lecture"
      component={LectureVideo}
      durationInFrames={Math.max(1, Math.ceil(timeline.total * fps))}
      fps={fps}
      width={timeline.width}
      height={timeline.height}
    />
  );
};
