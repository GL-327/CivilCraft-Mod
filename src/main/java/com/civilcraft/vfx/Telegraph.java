package com.civilcraft.vfx;

import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;

/**
 * Ground warning marker, drawn in light that the ground shows through. A dim wash shows the footprint inside a glowing rim. A
 * brighter fill grows over it as the countdown runs out, from the middle of a circle or ring and from the start of a line or cone, and
 * meets the rim at the moment of the hit. The rim brightens in the last third and pulses at the end, then the whole shape flashes and
 * {@link #onFire} callbacks run. On level ground a circle or a line is one picture for the wash and one that grows for the fill. On
 * broken ground, and for the other shapes, both are strips that hug what is under them. The wash, fill and rim sit at three heights
 * so they never share a face with the ground or each other. Damage code should use {@link #contains}, which is the exact footprint
 * the marker was drawn from.
 */
public final class Telegraph {
	private static final Map<ServerLevel, List<Telegraph>> ACTIVE = new HashMap<>();
	private static final int MAX_CELLS = 200;
	private static final int MAX_RIM = 28;
	/** Heights above the cell's base, in blocks: wash, fill and rim. */
	private static final float WASH_LIFT = 0.01f;
	private static final float FILL_LIFT = 0.02f;
	private static final float RIM_LIFT = 0.05f;
	/** The rim's picture is mostly glow: its bright line is about a sixth of this. */
	private static final float RIM_WIDTH = 0.8f;
	/** Ground that rises or falls less than this under a marker is level. */
	private static final double LEVEL = 0.05;
	private static final double SEARCH_UP = 6;
	private static final double SEARCH_DOWN = 10;

	/** One strip of ground marker, relative to the scene origin; {@code reveal} is the tick its fill appears. */
	private record Cell(double x, double y, double z, float yawDegrees, float length, float width, int reveal) {
		Xf xf(float lift) {
			return xf(lift, width);
		}

		Xf xf(float lift, float across) {
			return Xf.at(x, y + lift, z).rotY(yawDegrees).scale(length, 1, across);
		}
	}

	private final ServerLevel level;
	private final Shape shape;
	private final double yMin;
	private final double yMax;
	private final int ticks;
	private final Scene scene;
	private final List<Runnable> fireHooks = new ArrayList<>(2);
	private boolean fired;
	private boolean cancelled;

	private Telegraph(ServerLevel level, Shape shape, double yMin, double yMax, int ticks) {
		this.level = level;
		this.shape = shape;
		this.yMin = yMin - 3;
		this.yMax = yMax + 4;
		this.ticks = Math.max(1, ticks);
		this.scene = Scene.at(level, new Vec3(centreX(shape), (yMin + yMax) / 2, centreZ(shape)));
	}

	public static Telegraph circle(ServerLevel level, Vec3 center, double radius, int ticks, int colour) {
		Telegraph t = new Telegraph(level, new Shape.Circle(center.x, center.z, radius), center.y, center.y, ticks);
		t.build(colour, center, new double[] {1, 0}, radius, 0, radius, Geo.CIRCLE, center.y);
		return t;
	}

	public static Telegraph ring(ServerLevel level, Vec3 center, double innerRadius, double outerRadius, int ticks, int colour) {
		Telegraph t = new Telegraph(level, new Shape.Ring(center.x, center.z, innerRadius, outerRadius), center.y, center.y, ticks);
		t.build(colour, center, new double[] {1, 0}, outerRadius, innerRadius, outerRadius, Geo.RING, center.y);
		return t;
	}

	public static Telegraph line(ServerLevel level, Vec3 from, Vec3 to, double width, int ticks, int colour) {
		Shape.Line line = new Shape.Line(from.x, from.z, to.x, to.z, width);
		Telegraph t = new Telegraph(level, line, Math.min(from.y, to.y), Math.max(from.y, to.y), ticks);
		double len = line.length();
		double[] dir = len < 1e-6 ? new double[] {0, 1} : new double[] {(to.x - from.x) / len, (to.z - from.z) / len};
		t.build(colour, from, dir, width / 2, 0, len, Geo.LINE, to.y);
		return t;
	}

	/** {@code direction} is read horizontally; {@code angleDegrees} is the full opening, at most 180. */
	public static Telegraph cone(ServerLevel level, Vec3 origin, Vec3 direction, double angleDegrees, double length, int ticks, int colour) {
		Shape.Cone cone = Shape.cone(origin.x, origin.z, direction.x, direction.z, angleDegrees, length);
		Telegraph t = new Telegraph(level, cone, origin.y, origin.y, ticks);
		double across = cone.halfAngle() >= Math.PI / 2 - 1e-9 ? length : length * Math.sin(cone.halfAngle());
		t.build(colour, origin, new double[] {cone.dirX(), cone.dirZ()}, across, 0, length, Geo.CONE, origin.y);
		return t;
	}

	/** Telegraphs that have not fired or been cancelled yet. */
	public static List<Telegraph> active(ServerLevel level) {
		List<Telegraph> list = ACTIVE.get(level);
		return list == null ? List.of() : Collections.unmodifiableList(list);
	}

	static void reset() {
		ACTIVE.clear();
	}

	public boolean contains(Vec3 p) {
		return p.y >= yMin && p.y <= yMax && shape.contains(p.x, p.z);
	}

	public int ticksLeft() {
		return fired || cancelled ? 0 : Math.max(0, ticks - scene.age());
	}

	public Shape shape() {
		return shape;
	}

	public Scene scene() {
		return scene;
	}

	public Telegraph onFire(Runnable action) {
		fireHooks.add(action);
		return this;
	}

	public void cancel() {
		cancelled = true;
		scene.stop();
	}

	/** {@code kind} is one of the {@link Geo} shape constants; {@code uMax} is the half width across the axis. */
	private void build(int colour, Vec3 origin, double[] axis, double uMax, double from, double to, int kind, double endY) {
		List<Cell> found = null;
		double spacing = Math.max(1, Math.max(uMax, to) / 8);
		for (int attempt = 0; attempt < 4; attempt++) {
			found = rasterize(origin, axis, uMax, kind, spacing, from, to, endY);
			if (found.size() <= MAX_CELLS) {
				break;
			}
			spacing *= 1.4;
		}
		List<Cell> cells = found;
		cells.sort(Comparator.comparingInt(Cell::reveal));

		Vec3 base = scene.pos();
		List<Cell> rim = rimCells(base);
		boolean whole = level(cells) && (shape instanceof Shape.Circle || shape instanceof Shape.Line);
		int bright = FxMath.lighten(colour, 0.15);
		scene.budget(SceneVfx.Kind.ESSENTIAL, (whole ? 2 : cells.size()) + rim.size()).lifetime(ticks + 10);
		List<ItemDisplayElement> edge = new ArrayList<>(rim.size());
		Runnable[] flash = new Runnable[3];
		if (whole) {
			whole(colour, bright, cells.getFirst().y(), base, flash);
		} else {
			strips(colour, bright, cells, flash);
		}
		for (Cell c : rim) {
			edge.add(light("floor_rim", colour, c.xf(RIM_LIFT)));
		}

		int[] stage = {0};
		scene.every(2, () -> {
			int now = Timing.rimStage(scene.age(), ticks);
			if (now != stage[0] && !fired) {
				stage[0] = now;
				paint(edge, "floor_rim", now == 1 ? FxMath.lighten(colour, 0.45) : 0xFFFFFF);
			}
			if (!fired && !Viewers.bedrockNear(level, scene.pos()).isEmpty()) {
				int tint = stage[0] == 0 ? colour : stage[0] == 1 ? FxMath.lighten(colour, 0.45) : 0xFFFFFF;
				for (Cell c : rim) {
					Viewers.particle(level, base.add(c.x(), c.y() + 0.15, c.z()), Viewers.dust(tint, 1.1f), 1, 0.05, 0.02, 0.05, 0);
				}
			}
		});
		// The rim beats in the last ticks so the hit can be timed by eye as well as by the fill.
		for (int k = 1; k <= 3; k++) {
			int when = ticks - 2 * k;
			if (when > 2) {
				float wide = k % 2 == 1 ? 1.9f : 1f;
				scene.at(when, () -> across(edge, rim, wide, 1));
			}
		}
		scene.at(ticks, () -> {
			fired = true;
			unregister();
			flash[0].run();
			paint(edge, "floor_rim", 0xFFFFFF);
			across(edge, rim, 2.6f, 1);
			for (Runnable hook : fireHooks) {
				try {
					hook.run();
				} catch (RuntimeException e) {
					com.civilcraft.CivilCraft.LOGGER.error("Telegraph hook failed", e);
				}
			}
		});
		scene.at(ticks + 2, () -> {
			flash[1].run();
			paint(edge, "floor_rim", colour);
			across(edge, rim, 3.4f, 3);
		});
		scene.at(ticks + 5, () -> {
			flash[2].run();
			across(edge, rim, 0.05f, 3);
		});
		scene.onEnd(this::unregister);
		ACTIVE.computeIfAbsent(level, k -> new ArrayList<>()).add(this);
		scene.start();
	}

	private ItemDisplayElement light(String sprite, int colour, Xf xf) {
		return scene.add(Displays.fullBright(Displays.item(Fx.stack(sprite, colour), xf)));
	}

	private void paint(List<ItemDisplayElement> pieces, String sprite, int colour) {
		ItemStack stack = Fx.stack(sprite, colour);
		pieces.forEach(piece -> piece.setItem(stack));
		scene.touch();
	}

	private void across(List<ItemDisplayElement> edge, List<Cell> rim, float times, int over) {
		for (int i = 0; i < edge.size(); i++) {
			scene.tween(edge.get(i), rim.get(i).xf(RIM_LIFT, times * RIM_WIDTH), over);
		}
	}

	private static boolean level(List<Cell> cells) {
		if (cells.isEmpty()) {
			return false;
		}
		double first = cells.getFirst().y();
		return cells.stream().allMatch(cell -> Math.abs(cell.y() - first) < LEVEL);
	}

	/** Level ground: one picture for the footprint and one over it that grows without a step until it meets the rim. */
	private void whole(int colour, int bright, double y, Vec3 base, Runnable[] flash) {
		boolean round = shape instanceof Shape.Circle;
		String name = round ? "floor_disc" : "floor";
		ItemDisplayElement wash = light(round ? "floor_disc" : "floor_wash", colour, grown(1, y + WASH_LIFT, base));
		ItemDisplayElement fill = light(name + "_fill", bright, grown(0.02, y + FILL_LIFT, base));
		scene.at(1, () -> scene.tween(fill, grown(1, y + FILL_LIFT, base), Math.max(1, ticks - 1)));
		flash[0] = () -> paint(List.of(fill), name + "_flash", 0xFFFFFF);
		flash[1] = () -> paint(List.of(fill), name + "_fill", bright);
		flash[2] = () -> {
			paint(List.of(fill), round ? "floor_disc" : "floor_wash", FxMath.dim(colour, 0.6));
			paint(List.of(wash), round ? "floor_disc" : "floor_wash", FxMath.dim(colour, 0.35));
		};
	}

	/** The whole footprint as far as the fill has come, 0 to 1: a disc from its middle or a lane from its start. */
	private Xf grown(double share, double y, Vec3 base) {
		if (shape instanceof Shape.Circle c) {
			float across = (float) (2 * c.radius() * share);
			return Xf.at(c.x() - base.x, y, c.z() - base.z).scale(across, 1, across);
		}
		Shape.Line l = (Shape.Line) shape;
		double dx = l.toX() - l.fromX(), dz = l.toZ() - l.fromZ();
		return Xf.at(l.fromX() + dx * share / 2 - base.x, y, l.fromZ() + dz * share / 2 - base.z).rotY((float) Math.toDegrees(Math.atan2(-dz, dx)))
			.scale((float) (l.length() * share), 1, (float) l.width());
	}

	/** Broken ground, a ring or a cone: strips that lie on what is under them and light up as the fill reaches them. */
	private void strips(int colour, int bright, List<Cell> cells, Runnable[] flash) {
		List<ItemDisplayElement> fills = new ArrayList<>(cells.size());
		for (Cell c : cells) {
			fills.add(light("floor_wash", colour, c.xf(WASH_LIFT)));
		}
		int[] next = {0};
		scene.every(1, () -> {
			ItemStack lit = null;
			while (!fired && next[0] < cells.size() && cells.get(next[0]).reveal() <= scene.age()) {
				lit = lit == null ? Fx.stack("floor_fill", bright) : lit;
				ItemDisplayElement fill = fills.get(next[0]);
				fill.setItem(lit);
				scene.tween(fill, cells.get(next[0]).xf(FILL_LIFT), 1);
				next[0]++;
			}
		});
		flash[0] = () -> paint(fills, "floor_flash", 0xFFFFFF);
		flash[1] = () -> paint(fills, "floor_fill", bright);
		flash[2] = () -> paint(fills, "floor_wash", FxMath.dim(colour, 0.5));
	}

	/** The outline as thin strips lying on the ground, positions relative to the scene origin. */
	private List<Cell> rimCells(Vec3 base) {
		List<Cell> out = new ArrayList<>();
		BlockPos.MutableBlockPos scratch = new BlockPos.MutableBlockPos();
		double refY = (yMin + yMax) / 2 - 0.5;
		for (double[] seg : Timing.rim(shape, MAX_RIM)) {
			double dx = seg[2] - seg[0], dz = seg[3] - seg[1];
			double len = Math.hypot(dx, dz);
			if (len < 1e-6) {
				continue;
			}
			double mx = (seg[0] + seg[2]) / 2, mz = (seg[1] + seg[3]) / 2;
			double y = Math.max(ground(mx, mz, refY, scratch), Math.max(ground(seg[0], seg[1], refY, scratch), ground(seg[2], seg[3], refY, scratch)));
			if (Double.isNaN(y)) {
				continue;
			}
			float yaw = (float) Math.toDegrees(Math.atan2(-dz, dx));
			// A touch longer than the piece so the corners of neighbours meet instead of leaving a notch.
			out.add(new Cell(mx - base.x, y + 0.03 - base.y, mz - base.z, yaw, (float) len + 0.1f, RIM_WIDTH, 0));
		}
		return out;
	}

	private void unregister() {
		List<Telegraph> list = ACTIVE.get(level);
		if (list != null) {
			list.remove(this);
		}
	}

	/**
	 * Cuts the shape into strips along its own axis. Each strip is clipped analytically per shape so edges are
	 * exact, and long strips are split so every piece hugs the ground under it.
	 */
	private List<Cell> rasterize(Vec3 origin, double[] axis, double uMax, int kind, double spacing, double from, double to, double endY) {
		List<Cell> cells = new ArrayList<>();
		BlockPos.MutableBlockPos scratch = new BlockPos.MutableBlockPos();
		double ax = axis[0], az = axis[1];
		double nx = -az, nz = ax;
		float yaw = (float) Math.toDegrees(Math.atan2(-az, ax));
		int rows = Math.max(1, (int) Math.ceil(2 * uMax / spacing));
		double rowWidth = 2 * uMax / rows;
		double segMax = Math.max(4, spacing * 3);
		double span = Math.max(1e-6, to - from);
		double half = shape instanceof Shape.Cone cone ? cone.halfAngle() : 0;
		for (int r = 0; r < rows; r++) {
			double u = -uMax + (r + 0.5) * rowWidth;
			double[][] ranges = Geo.rowRanges(kind, u, uMax, from, to, half);
			for (double[] range : ranges) {
				int pieces = Geo.pieces(range[0], range[1], segMax);
				double step = (range[1] - range[0]) / pieces;
				for (int p = 0; p < pieces; p++) {
					double t0 = range[0] + p * step;
					double tm = t0 + step / 2;
					double cx = origin.x + ax * t0 + nx * u;
					double cz = origin.z + az * t0 + nz * u;
					double mx = origin.x + ax * tm + nx * u;
					double mz = origin.z + az * tm + nz * u;
					double ex = origin.x + ax * (t0 + step) + nx * u;
					double ez = origin.z + az * (t0 + step) + nz * u;
					double refY = kind == Geo.LINE ? Geo.lerp(origin.y, endY, tm / span) : origin.y;
					double y = Math.max(ground(mx, mz, refY, scratch), Math.max(ground(cx, cz, refY, scratch), ground(ex, ez, refY, scratch)));
					if (Double.isNaN(y)) {
						continue;
					}
					double dist = Math.hypot(mx - origin.x, mz - origin.z);
					double share = Geo.clamp01(kind == Geo.LINE ? tm / span : kind == Geo.RING ? (dist - from) / (to - from) : dist / to);
					int reveal = Timing.telegraphReveal(share, ticks);
					// Centre of the strip, not its start: the block's pivot is its middle.
					Vec3 base = scene.pos();
					cells.add(new Cell(mx - base.x, y + 0.03 - base.y, mz - base.z, yaw, (float) step, (float) rowWidth, reveal));
				}
			}
		}
		return cells;
	}

	private double ground(double x, double z, double refY, BlockPos.MutableBlockPos scratch) {
		return Terrain.surface(level, x, z, refY, (int) SEARCH_UP, (int) SEARCH_DOWN, scratch);
	}

	private static double centreX(Shape s) {
		return switch (s) {
			case Shape.Circle c -> c.x();
			case Shape.Ring r -> r.x();
			case Shape.Line l -> (l.fromX() + l.toX()) / 2;
			case Shape.Cone c -> c.x();
		};
	}

	private static double centreZ(Shape s) {
		return switch (s) {
			case Shape.Circle c -> c.z();
			case Shape.Ring r -> r.z();
			case Shape.Line l -> (l.fromZ() + l.toZ()) / 2;
			case Shape.Cone c -> c.z();
		};
	}
}
