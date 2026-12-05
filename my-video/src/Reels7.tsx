import React from "react";
import { loadFont } from "@remotion/fonts";
import {
  AbsoluteFill,
  CalculateMetadataFunction,
  Img,
  staticFile,
  useCurrentFrame,
} from "remotion";

// 릴스7: white page, big yellow condensed word in the middle. Photos pop onto a pile one by
// one (hard cuts, no animation), filling a column from top to bottom behind/around the word;
// then they come off again in the same order until only the word is left. Loops.
// Photos are pre-scaled to their exact on-screen size, so nothing is resampled here.

export type Reels7Photo = { readonly src: string; readonly x: number; readonly y: number; readonly w: number; readonly h: number };

export type Reels7Props = {
  readonly photos: Reels7Photo[];
  readonly text: string;
  readonly stepFrames?: number; // frames between photos (default 5 = 1/6 s)
  readonly introFrames?: number; // word alone at the start (default 9)
  readonly holdFrames?: number; // full pile (default 18)
  readonly outroFrames?: number; // word alone at the end (default 24)
  readonly speed?: number; // 1 = default pace; 0.9 = 10% slower (all timings × 1/0.9)
  readonly removeSpeed?: number; // pace of photos coming off (default 1 = original speed)
  readonly color?: string; // word colour (default yellow #FFE500)
};

const FONT = "Anton";
loadFont({ family: FONT, url: staticFile("fonts/anton-latin-400-normal.woff2"), weight: "400" });

const t = (p: Reels7Props) => {
  const k = 1 / (p.speed ?? 1);
  return {
    step: (p.stepFrames ?? 5) * k,
    out: (p.stepFrames ?? 5) / (p.removeSpeed ?? 1),
    intro: Math.round((p.introFrames ?? 9) * k),
    hold: Math.round((p.holdFrames ?? 18) * k),
    outro: Math.round((p.outroFrames ?? 24) * k),
  };
};

export const calculateReels7Metadata: CalculateMetadataFunction<Reels7Props> = ({ props }) => {
  const { step, out, intro, hold, outro } = t(props);
  const n = props.photos.length;
  return { durationInFrames: Math.round(intro + n * step + hold + n * out + outro), fps: 30 };
};

export const Reels7: React.FC<Reels7Props> = (props) => {
  const frame = useCurrentFrame();
  const { step, out, intro, hold } = t(props);
  const n = props.photos.length;
  const shown = Math.min(n, Math.max(0, Math.floor((frame - intro) / step) + 1));
  const removeStart = intro + n * step + hold;
  const removed = frame < removeStart ? 0 : Math.min(n, Math.floor((frame - removeStart) / out) + 1);

  return (
    <AbsoluteFill style={{ backgroundColor: "#ffffff" }}>
      {props.photos.map((p, i) =>
        i < shown && i >= removed ? (
          <Img
            key={i}
            src={staticFile(p.src)}
            style={{ position: "absolute", left: p.x, top: p.y, width: p.w, height: p.h, display: "block" }}
          />
        ) : null,
      )}
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div
          style={{
            fontFamily: `"${FONT}", sans-serif`,
            color: props.color ?? "#FFE500",
            fontSize: 330,
            lineHeight: 0.86,
            textAlign: "center",
            letterSpacing: -2,
            whiteSpace: "pre",
          }}
        >
          {/* one word per line, like the reference ("THIS / IS / MY / WORK") */}
          {props.text.split(/\s+/).map((w, i) => (
            <div key={i}>{w}</div>
          ))}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
