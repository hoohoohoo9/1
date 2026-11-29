import React from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  interpolate,
  OffthreadVideo,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// 릴스2: the 1080×1920 frame is split into three stacked panels (top / middle / bottom).
// Each panel holds a photo or a video. All three start blurred together and become
// sharp within UNBLUR_SECONDS, then stay sharp until the end.

export type Reels2Item = {
  readonly src: string; // file inside public/
  readonly type: "image" | "video";
};

export type Reels2Props = {
  readonly items: Reels2Item[];
};

export const UNBLUR_SECONDS = 3;
const MAX_BLUR = 30; // px at the start
const PANEL_HEIGHT = 1920 / 3;

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = Easing.bezier(0.37, 0, 0.63, 1); // gentle ease-in-out

export const Reels2: React.FC<Reels2Props> = ({ items }) => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#000000" }}>
      {items.slice(0, 3).map((item, i) => (
        <Panel key={i} item={item} top={i * PANEL_HEIGHT} />
      ))}
    </AbsoluteFill>
  );
};

const Panel: React.FC<{ item: Reels2Item; top: number }> = ({ item, top }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = [0, UNBLUR_SECONDS * fps];
  const style: React.CSSProperties = {
    position: "absolute",
    inset: 0,
    width: "100%",
    height: "100%",
    objectFit: "cover",
    filter: `blur(${interpolate(frame, t, [MAX_BLUR, 0], { ...clamp, easing: ease })}px)`,
    // A little extra size while blurred, so the soft blur edges stay outside the panel.
    scale: interpolate(frame, t, [1.15, 1], { ...clamp, easing: ease }),
  };
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        top,
        width: 1080,
        height: PANEL_HEIGHT,
        overflow: "hidden",
      }}
    >
      {item.type === "video" ? (
        <OffthreadVideo src={staticFile(item.src)} muted style={style} />
      ) : (
        <Img src={staticFile(item.src)} style={style} />
      )}
    </div>
  );
};
