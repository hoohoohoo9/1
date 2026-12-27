import React from "react";
import {
  AbsoluteFill,
  CalculateMetadataFunction,
  Easing,
  Img,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// 릴스4: "viewfinder" reel. For each photo:
//   1. the whole photo on white with a white frame + 3×3 grid marking the subject (HOLD s),
//   2. a quick push to the left reveals that framed part full screen (HOLD s),
//   3. push again to the next photo.
// Both views are pre-rendered at exact output size (Lanczos, from the original), so Remotion
// only positions pixels 1:1 and nothing is rescaled in the browser.

export type Reels4Item = {
  readonly wide: string; // public/ path, photo fitted into 1080×1920 (no upscaling of the frame)
  readonly wideW: number;
  readonly wideH: number;
  readonly crop: string; // public/ path, the framed part at 1080×1920
  // Frame box in wide-image pixels.
  readonly box: { x: number; y: number; w: number; h: number };
};

export type Reels4Props = {
  readonly items: Reels4Item[];
  readonly holdSeconds?: number; // each view (default 1)
  readonly pushSeconds?: number; // each slide (default 0.3)
  readonly background?: string;
};

const W = 1080;
const H = 1920;

const timing = (p: Reels4Props) => ({
  hold: p.holdSeconds ?? 1,
  push: p.pushSeconds ?? 0.3,
});

export const calculateReels4Metadata: CalculateMetadataFunction<Reels4Props> = ({ props }) => {
  const fps = 30;
  const { hold, push } = timing(props);
  const views = props.items.length * 2;
  const seconds = views * hold + (views - 1) * push;
  return { durationInFrames: Math.round(seconds * fps), fps };
};

const ease = Easing.bezier(0.65, 0, 0.35, 1); // quick in-out, like a swipe

export const Reels4: React.FC<Reels4Props> = (props) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { hold, push } = timing(props);
  const bg = props.background ?? "#ffffff";
  const views = props.items.flatMap((item) => [
    { kind: "wide" as const, item },
    { kind: "crop" as const, item },
  ]);

  const step = (hold + push) * fps;
  const i = Math.min(Math.floor(frame / step), views.length - 1);
  const local = frame - i * step;
  const pushing = i < views.length - 1 && local > hold * fps;
  const p = pushing
    ? interpolate(local, [hold * fps, step], [0, 1], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
        easing: ease,
      })
    : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: bg, overflow: "hidden" }}>
      <View view={views[i]} x={-W * p} bg={bg} />
      {pushing ? <View view={views[i + 1]} x={W * (1 - p)} bg={bg} /> : null}
    </AbsoluteFill>
  );
};

const View: React.FC<{
  view: { kind: "wide" | "crop"; item: Reels4Item };
  x: number;
  bg: string;
}> = ({ view, x, bg }) => {
  const { item } = view;
  return (
    <div
      style={{
        position: "absolute",
        left: Math.round(x),
        top: 0,
        width: W,
        height: H,
        backgroundColor: bg,
      }}
    >
      {view.kind === "crop" ? (
        <Img src={staticFile(item.crop)} style={{ width: W, height: H, display: "block" }} />
      ) : (
        <div
          style={{
            position: "absolute",
            left: Math.round((W - item.wideW) / 2),
            top: Math.round((H - item.wideH) / 2),
            width: item.wideW,
            height: item.wideH,
          }}
        >
          <Img
            src={staticFile(item.wide)}
            style={{ width: item.wideW, height: item.wideH, display: "block" }}
          />
          <Viewfinder box={item.box} />
        </div>
      )}
    </div>
  );
};

// White frame with rule-of-thirds lines, like a camera's crop guide.
const Viewfinder: React.FC<{ box: Reels4Item["box"] }> = ({ box }) => {
  const line = "rgba(255,255,255,0.75)";
  return (
    <div
      style={{
        position: "absolute",
        left: box.x,
        top: box.y,
        width: box.w,
        height: box.h,
        boxSizing: "border-box",
        border: "4px solid #ffffff",
        boxShadow: "0 0 0 1px rgba(0,0,0,0.15)",
      }}
    >
      {[1, 2].map((k) => (
        <React.Fragment key={k}>
          <div
            style={{
              position: "absolute",
              left: `${(k * 100) / 3}%`,
              top: 0,
              bottom: 0,
              width: 2,
              marginLeft: -1,
              backgroundColor: line,
            }}
          />
          <div
            style={{
              position: "absolute",
              top: `${(k * 100) / 3}%`,
              left: 0,
              right: 0,
              height: 2,
              marginTop: -1,
              backgroundColor: line,
            }}
          />
        </React.Fragment>
      ))}
    </div>
  );
};
