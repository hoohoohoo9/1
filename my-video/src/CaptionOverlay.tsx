import React from "react";
import { AbsoluteFill } from "remotion";
import { Caption } from "./PointReveal";

// Transparent caption layer (render as a PNG sequence) to lay over footage with ffmpeg.
export type CaptionOverlayProps = {
  readonly text: string;
  readonly top: number; // vertical centre in px (1920 frame)
  readonly size: number; // font size in px
  readonly animate?: boolean; // default false: static text, no fade
};

export const CaptionOverlay: React.FC<CaptionOverlayProps> = ({ text, top, size, animate = false }) => (
  <AbsoluteFill>
    <Caption text={text} top={top} size={size} animate={animate} />
  </AbsoluteFill>
);
