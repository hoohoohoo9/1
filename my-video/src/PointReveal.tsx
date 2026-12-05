import React from "react";
import { loadFont } from "@remotion/fonts";
import {
  AbsoluteFill,
  CalculateMetadataFunction,
  Easing,
  Img,
  interpolate,
  random,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// A point is a rectangle of the photo, given as fractions (0–1) of its width/height.
export type Point = {
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
  readonly label: string;
  readonly labelPosition?: "above" | "below"; // optional; picked automatically if omitted
  // Points with the same step appear together. Defaults to the point's index.
  readonly step?: number;
};

const stepCount = (points: Point[]) =>
  points.reduce((m, p, i) => Math.max(m, (p.step ?? i) + 1), 0);

// Soft style keeps going after the named points: the rest of the photo is
// filled in by a grid of the same soft blobs, so the ending never "snaps".
const FILL_COLS = 4;
const FILL_ROWS = 5;
const FILL_PER_STEP = 3;
const FILL_STEP_SECONDS = 0.3;

type Scheduled = { point: Point; start: number };

const GRID = 3;
const TILE_FADE_SECONDS = 2.2;

const schedule = (
  points: Point[],
  secondsPerPoint: number,
  soft: boolean,
  grid = false,
  order?: number[],
) => {
  if (grid) {
    // 3×3 tiles, each fading in on its own, in a shuffled (but repeatable) order.
    const tiles: Point[] = [];
    for (let r = 0; r < GRID; r++) {
      for (let c = 0; c < GRID; c++) {
        tiles.push({ x: c / GRID, y: r / GRID, w: 1 / GRID, h: 1 / GRID, label: "" });
      }
    }
    const items: Scheduled[] = tiles
      .map((tile, i) => ({
        tile,
        key: order && order.includes(i + 1) ? order.indexOf(i + 1) : 100 + random(`grid-${i}`),
      }))
      .sort((a, b) => a.key - b.key)
      // Slightly irregular spacing so it doesn't tick like a metronome.
      .map(({ tile }, k) => ({
        point: tile,
        start:
          INTRO_SECONDS +
          k * secondsPerPoint +
          (random(`grid-jitter-${k}`) - 0.5) * 0.3 * secondsPerPoint,
      }));
    return {
      items,
      // Let the last tiles finish most of their (long) fade first.
      revealStart:
        INTRO_SECONDS + tiles.length * secondsPerPoint + TILE_FADE_SECONDS * 0.7,
    };
  }
  const items: Scheduled[] = points.map((p, i) => {
    const step = p.step ?? i;
    const before = points.slice(0, i).filter((q, j) => (q.step ?? j) === step).length;
    return { point: p, start: INTRO_SECONDS + step * secondsPerPoint + before * 0.2 };
  });
  const namedEnd = INTRO_SECONDS + stepCount(points) * secondsPerPoint;
  if (!soft) {
    return { items, revealStart: namedEnd };
  }
  const cells: Point[] = [];
  for (let r = 0; r < FILL_ROWS; r++) {
    for (let c = 0; c < FILL_COLS; c++) {
      cells.push({
        x: c / FILL_COLS,
        y: r / FILL_ROWS,
        w: 1 / FILL_COLS,
        h: 1 / FILL_ROWS,
        label: "",
      });
    }
  }
  const fillOrder = cells
    .map((cell, i) => ({ cell, key: random(`fill-${i}`) }))
    .sort((a, b) => a.key - b.key);
  fillOrder.forEach(({ cell }, k) => {
    items.push({
      point: cell,
      start:
        namedEnd +
        Math.floor(k / FILL_PER_STEP) * FILL_STEP_SECONDS +
        (k % FILL_PER_STEP) * 0.1,
    });
  });
  const fillEnd =
    namedEnd + Math.ceil(cells.length / FILL_PER_STEP) * FILL_STEP_SECONDS + 0.5;
  return { items, revealStart: fillEnd };
};

export type PointRevealProps = {
  readonly photo: string; // file name inside public/
  readonly photoWidth: number;
  readonly photoHeight: number;
  readonly title: string;
  readonly points: Point[];
  readonly secondsPerPoint: number;
  // "pop": outlined pieces with labels. "soft": borderless pieces that fade in with feathered edges.
  // "grid": the photo is split into 3×3 tiles that fade in one by one in random order.
  readonly style?: "pop" | "soft" | "grid";
  readonly background?: string;
  // "blur": instead of an empty background, the whole photo sits underneath,
  // blurred and dimmed, so the frame is never empty.
  readonly underlay?: "none" | "blur";
  // Grid style only: tile numbers in the order they appear (1 2 3 / 4 5 6 / 7 8 9).
  // Random order if omitted.
  readonly order?: number[];
  // Seconds the finished photo stays on screen at the end (default 2).
  readonly holdSeconds?: number;
  // Fixed total length in seconds; overrides the computed length (cuts the end).
  readonly durationSeconds?: number;
  // Optional word shown over the video (e.g. a place name), in a thin italic serif.
  readonly caption?: string;
};

const CAPTION_FONT = "Cormorant Garamond";
loadFont({
  family: CAPTION_FONT,
  url: staticFile("fonts/cormorant-garamond-latin-400-italic.woff2"),
  weight: "400",
  style: "italic",
});

const INTRO_SECONDS = 0.6;
const REVEAL_SECONDS = 1.2;
const HOLD_SECONDS = 2;

const FONT =
  '"Pretendard", "Noto Sans KR", "Apple SD Gothic Neo", "Malgun Gothic", "WenQuanYi Zen Hei", sans-serif';
const ACCENT = "#ff4d6d";
const INK = "#1d1d1f";

const BOX_WIDTH = 920; // photo width on screen (1080 frame, 80px side margins)
const BOX_TOP = 400;

export const calculatePointRevealMetadata: CalculateMetadataFunction<
  PointRevealProps
> = ({ props }) => {
  const fps = 30;
  const { revealStart } = schedule(
    props.points,
    props.secondsPerPoint,
    props.style !== "pop" && props.style !== undefined,
    props.style === "grid",
    props.order,
  );
  const seconds =
    props.durationSeconds ??
    revealStart + REVEAL_SECONDS + (props.holdSeconds ?? HOLD_SECONDS);
  return { durationInFrames: Math.ceil(seconds * fps), fps };
};

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

export const PointReveal: React.FC<PointRevealProps> = ({
  photo,
  photoWidth,
  photoHeight,
  title,
  points,
  secondsPerPoint,
  style = "pop",
  background = "#ffffff",
  underlay = "none",
  order,
  caption,
}) => {
  const { fps } = useVideoConfig();
  const soft = style !== "pop";
  const grid = style === "grid";
  // Soft style fills the whole 1080×1920 frame (like object-fit: cover); edges get cropped.
  const coverScale = Math.max(1080 / photoWidth, 1920 / photoHeight);
  const boxWidth = soft ? photoWidth * coverScale : BOX_WIDTH;
  const boxHeight = soft ? photoHeight * coverScale : (BOX_WIDTH * photoHeight) / photoWidth;
  const plan = schedule(points, secondsPerPoint, soft, grid, order);
  const revealStart = plan.revealStart * fps;

  return (
    <AbsoluteFill style={{ backgroundColor: background, fontFamily: FONT }}>
      {title ? <Title text={title} /> : null}
      <div
        style={{
          position: "absolute",
          left: (1080 - boxWidth) / 2,
          top: soft ? (1920 - boxHeight) / 2 : BOX_TOP,
          width: boxWidth,
          height: boxHeight,
        }}
      >
        {underlay === "blur" ? (
          <Img
            src={staticFile(photo)}
            style={{
              position: "absolute",
              inset: 0,
              width: "100%",
              height: "100%",
              objectFit: "cover",
              filter: "blur(40px) brightness(0.55) saturate(0.8)",
              scale: 1.1,
            }}
          />
        ) : null}
        <Sequence from={Math.round(revealStart)} layout="none">
          <FullPhoto src={staticFile(photo)} soft={soft} />
        </Sequence>
        {plan.items.map(({ point: p, start }, i) => (
          <Sequence
            key={i}
            from={Math.round(start * fps)}
            layout="none"
          >
            <PointPiece
              soft={soft}
              grid={grid}
              point={p}
              index={i}
              src={staticFile(photo)}
              boxWidth={boxWidth}
              boxHeight={boxHeight}
              revealAt={Math.round(revealStart - start * fps)}
            />
          </Sequence>
        ))}
      </div>
      {caption ? <Caption text={caption} /> : null}
    </AbsoluteFill>
  );
};

// Fades in softly (blur → sharp, letters drawing slightly together) and stays.
export const Caption: React.FC<{
  text: string;
  top?: number;
  size?: number;
  animate?: boolean; // false = shown in its final state from the first frame
}> = ({ text, top = 1920 / 3, size = 133, animate = true }) => {
  const current = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = [0.4 * fps, 2.4 * fps];
  const frame = animate ? current : t[1];
  const ease = Easing.bezier(0.22, 1, 0.36, 1);
  return (
    // Centred on the line between grid rows 1–2–3 and 4–5–6 (one third down).
    // The line stays level; the letters lean an extra 10° (skew), like a stronger italic.
    <div
      style={{
        position: "absolute",
        left: 540,
        top,
        transform: "translate(-50%, -50%) skewX(-10deg)",
        whiteSpace: "nowrap",
      }}
    >
      <div
        style={{
          fontFamily: `"${CAPTION_FONT}", serif`,
          fontStyle: "italic",
          fontWeight: 400, // ~30% heavier than the earlier 300
          fontSize: size, // default 133 = 70% of the original 190
          color: "#ffffff",
          textShadow: "0 2px 30px rgba(0,0,0,0.35), 0 1px 4px rgba(0,0,0,0.25)",
          letterSpacing: `${interpolate(frame, t, [0.16, 0.04], { ...clamp, easing: ease })}em`,
          opacity: interpolate(frame, t, [0, 0.75], { ...clamp, easing: ease }),
          filter: `blur(${interpolate(frame, t, [10, 0], { ...clamp, easing: ease })}px)`,
          translate: interpolate(frame, t, ["0px 24px", "0px 0px"], { ...clamp, easing: ease }),
        }}
      >
        {text}
      </div>
    </div>
  );
};

const Title: React.FC<{ text: string }> = ({ text }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <div
      style={{
        position: "absolute",
        top: 170,
        left: 80,
        right: 80,
        textAlign: "center",
        fontSize: 84,
        fontWeight: 800,
        color: INK,
        letterSpacing: -2,
        opacity: interpolate(frame, [0, 0.6 * fps], [0, 1], clamp),
        translate: interpolate(frame, [0, 0.6 * fps], ["0px 40px", "0px 0px"], {
          ...clamp,
          easing: Easing.bezier(0.16, 1, 0.3, 1),
        }),
      }}
    >
      {text}
    </div>
  );
};

const FullPhoto: React.FC<{ src: string; soft: boolean }> = ({ src, soft }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <Img
      src={src}
      style={{
        position: "absolute",
        inset: 0,
        width: "100%",
        height: "100%",
        objectFit: "cover",
        borderRadius: soft ? 0 : 32,
        boxShadow: soft ? "none" : "0 30px 80px rgba(0,0,0,0.18)",
        opacity: interpolate(frame, [0, (soft ? 1.6 : REVEAL_SECONDS) * fps], [0, 1], {
          ...clamp,
          easing: Easing.bezier(0.33, 1, 0.68, 1),
        }),
        scale: interpolate(frame, [0, REVEAL_SECONDS * fps], [soft ? 1 : 0.96, 1], {
          ...clamp,
          easing: Easing.bezier(0.16, 1, 0.3, 1),
        }),
      }}
    />
  );
};

// Soft style: each point is built from several overlapping, irregular, very soft
// blobs so the region has no clear outline and melts into the black.
const BLOBS = 6;
const BLOB_MASK =
  "radial-gradient(closest-side, rgba(0,0,0,0.9) 0%, rgba(0,0,0,0.55) 45%, rgba(0,0,0,0.15) 75%, transparent 100%)";

const SoftPiece: React.FC<{
  point: Point;
  index: number;
  src: string;
  boxWidth: number;
  boxHeight: number;
}> = ({ point, index, src, boxWidth, boxHeight }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const px = point.x * boxWidth;
  const py = point.y * boxHeight;
  const pw = point.w * boxWidth;
  const ph = point.h * boxHeight;

  return (
    <>
      {new Array(BLOBS).fill(0).map((_, b) => {
        const r = (k: string) => random(`${index}-${b}-${k}`);
        // Blob size 60–110% of the region, centre anywhere inside it.
        const w = pw * (0.6 + r("w") * 0.5) + 60;
        const h = ph * (0.6 + r("h") * 0.5) + 60;
        const cx = px + pw * (0.15 + r("x") * 0.7);
        const cy = py + ph * (0.15 + r("y") * 0.7);
        const left = cx - w / 2;
        const top = cy - h / 2;
        const delay = r("d") * 0.25 * fps;
        const t = [delay, delay + 0.9 * fps];
        return (
          <div
            key={b}
            style={{
              position: "absolute",
              left,
              top,
              width: w,
              height: h,
              overflow: "hidden",
              maskImage: BLOB_MASK,
              WebkitMaskImage: BLOB_MASK,
              opacity: interpolate(frame, t, [0, 1], {
                ...clamp,
                easing: Easing.bezier(0.45, 0, 0.55, 1),
              }),
              filter: `blur(${interpolate(frame, t, [10, 0], clamp)}px)`,
            }}
          >
            <Img
              src={src}
              style={{
                position: "absolute",
                left: -left,
                top: -top,
                width: boxWidth,
                height: boxHeight,
                objectFit: "cover",
                maxWidth: "none",
              }}
            />
          </div>
        );
      })}
    </>
  );
};

// Grid style: each tile is a little larger than its cell and its edges are
// feathered, so neighbouring tiles overlap and no hard grid lines show.
// The fade only covers the extra margin; the cell itself is fully opaque, so
// once neighbours are in, they overlap without leaving a seam.
const TILE_OVERLAP = 0.3; // fraction of a cell added on every side
const EDGE_STOP = `${((TILE_OVERLAP / (1 + 2 * TILE_OVERLAP)) * 100).toFixed(2)}%`;
const EDGE_END = `${(100 - (TILE_OVERLAP / (1 + 2 * TILE_OVERLAP)) * 100).toFixed(2)}%`;
const TILE_EDGE = `linear-gradient(to right, transparent, black ${EDGE_STOP}, black ${EDGE_END}, transparent), linear-gradient(to bottom, transparent, black ${EDGE_STOP}, black ${EDGE_END}, transparent)`;

const GridTile: React.FC<{
  point: Point;
  src: string;
  boxWidth: number;
  boxHeight: number;
}> = ({ point, src, boxWidth, boxHeight }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cw = point.w * boxWidth;
  const ch = point.h * boxHeight;
  const left = point.x * boxWidth - cw * TILE_OVERLAP;
  const top = point.y * boxHeight - ch * TILE_OVERLAP;
  const width = cw * (1 + 2 * TILE_OVERLAP);
  const height = ch * (1 + 2 * TILE_OVERLAP);
  const t = [0, TILE_FADE_SECONDS * fps];
  return (
    <div
      style={{
        position: "absolute",
        left,
        top,
        width,
        height,
        overflow: "hidden",
        maskImage: TILE_EDGE,
        maskComposite: "intersect",
        WebkitMaskImage: TILE_EDGE,
        WebkitMaskComposite: "source-in",
        opacity: interpolate(frame, t, [0, 1], {
          ...clamp,
          easing: Easing.bezier(0.37, 0, 0.63, 1), // gentle ease-in-out
        }),
        filter: `blur(${interpolate(frame, t, [14, 0], {
          ...clamp,
          easing: Easing.bezier(0.33, 1, 0.68, 1),
        })}px)`,
      }}
    >
      <Img
        src={src}
        style={{
          position: "absolute",
          left: -left,
          top: -top,
          width: boxWidth,
          height: boxHeight,
          objectFit: "cover",
          maxWidth: "none",
        }}
      />
    </div>
  );
};

const PointPiece: React.FC<{
  soft: boolean;
  grid?: boolean;
  point: Point;
  index: number;
  src: string;
  boxWidth: number;
  boxHeight: number;
  revealAt: number; // frame (local) when the full photo starts appearing
}> = ({ soft, grid, point, index, src, boxWidth, boxHeight, revealAt }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const left = point.x * boxWidth;
  const top = point.y * boxHeight;
  const width = point.w * boxWidth;
  const height = point.h * boxHeight;

  if (grid) {
    return (
      <GridTile point={point} src={src} boxWidth={boxWidth} boxHeight={boxHeight} />
    );
  }
  if (soft) {
    return (
      <SoftPiece
        point={point}
        index={index}
        src={src}
        boxWidth={boxWidth}
        boxHeight={boxHeight}
      />
    );
  }


  const pop = interpolate(frame, [0, 0.5 * fps], [0, 1], {
    ...clamp,
    easing: Easing.spring({ damping: 12, mass: 0.6 }),
  });
  // Piece outline fades out as the whole photo comes in, so the result looks seamless.
  const merge = interpolate(frame, [revealAt, revealAt + REVEAL_SECONDS * fps], [1, 0], clamp);

  // Label goes below the piece when there's room, otherwise above it.
  const labelBelow = point.labelPosition
    ? point.labelPosition === "below"
    : top + height + 90 < boxHeight;
  const labelCenter = Math.min(Math.max(left + width / 2, 150), boxWidth - 150);

  return (
    <>
      <div
        style={{
          position: "absolute",
          left,
          top,
          width,
          height,
          overflow: "hidden",
          borderRadius: 20 * merge,
          outline: `${6 * merge}px solid ${ACCENT}`,
          boxShadow: `0 20px 50px rgba(0,0,0,${0.22 * merge})`,
          opacity: interpolate(frame, [0, 0.2 * fps], [0, 1], clamp),
          scale: pop,
          zIndex: 1,
        }}
      >
        <Img
          src={src}
          style={{
            position: "absolute",
            left: -left,
            top: -top,
            width: boxWidth,
            height: boxHeight,
            objectFit: "cover",
            maxWidth: "none",
          }}
        />
      </div>
      <div
        style={{
          position: "absolute",
          left: labelCenter,
          top: labelBelow ? top + height + 20 : top - 20,
          translate: labelBelow ? "-50% 0" : "-50% -100%",
          display: "flex",
          alignItems: "center",
          gap: 14,
          padding: "12px 26px 12px 14px",
          borderRadius: 999,
          backgroundColor: INK,
          color: "#ffffff",
          fontSize: 44,
          fontWeight: 700,
          whiteSpace: "nowrap",
          zIndex: 2,
          opacity: interpolate(frame, [0.25 * fps, 0.55 * fps], [0, 1], clamp),
          scale: interpolate(frame, [0.25 * fps, 0.55 * fps], [0.7, 1], {
            ...clamp,
            easing: Easing.bezier(0.16, 1, 0.3, 1),
          }),
        }}
      >
        <span
          style={{
            width: 52,
            height: 52,
            borderRadius: 999,
            backgroundColor: ACCENT,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontSize: 32,
          }}
        >
          {index + 1}
        </span>
        {point.label}
      </div>
    </>
  );
};
