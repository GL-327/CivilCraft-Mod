package com.civilcraft.world.copies.piece;

import static com.civilcraft.world.copies.land.Noise.at;
import static com.civilcraft.world.copies.land.Noise.mix;
import static com.civilcraft.world.copies.land.Noise.step;

import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Dresser;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SnowLayerBlock;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The land of E12: high mountains in snow, a valley with a frozen lake in it and on the north side of the lake one wall 375 high and more
 * than a thousand across with a road cut into it. Behind the wall there is a basin of old snow near the top of the world.
 */
public final class CrossingLand extends Land {
	/** The blocks of the copy it is made of: three kinds of rock, rock with rime on it, old snow, snow that has been walked on and the four ores from the plainest to the best. */
	public record Palette(BlockState stone, BlockState slate, BlockState warm, BlockState rime, BlockState firn, BlockState trod, BlockState[] ores) {
	}

	public static final int LAKE = 0, WALL = 1, SNOWS = 2, ICE = 3, WOODS = 4;

	/** Where people step out, from the middle of the wall: on the shore, with all of it before them. */
	public static final int ARRIVAL_X = -60, ARRIVAL_Z = 124;
	/** Where the hole is that a feather would leave: at the outer edge of the last turn, the highest there is. */
	public static final int FEATHER_X = -183, FEATHER_Z = -238, FEATHER = (int) Math.floor(CrossingRoad.high(CrossingRoad.rampTo(5) + CrossingRoad.ROUND * Math.PI / 2) + 0.03);
	/** The yard of the inn behind the saddle. */
	public static final int YARD_X = -170, YARD_Z = -382, YARD = CrossingRoad.INN;

	/** The middle of the wall in the world. */
	public final int x, z;
	public final CrossingWorks works;
	private final Palette p;
	private final List<SetPiece> pieces;
	private final BlockState air = Blocks.AIR.defaultBlockState(), bed = b("bedrock"), snow = b("snow_block"), layer = b("snow"), packed = b("packed_ice"), blue = b("blue_ice"), ice = b("ice"), water = b("water"),
		gravel = b("gravel"), deep = b("deepslate");
	private final BlockState[] layers = new BlockState[9];

	public CrossingLand(long seed, int arrivalX, int arrivalZ, Palette palette) {
		super(seed);
		this.x = arrivalX - ARRIVAL_X;
		this.z = arrivalZ - ARRIVAL_Z;
		this.p = palette;
		for (int i = 1; i <= 8; i++) {
			layers[i] = layer.setValue(SnowLayerBlock.LAYERS, i);
		}
		this.works = new CrossingWorks(palette);
		// The wall is made here and not by a shape. This only keeps structures, trees and the ore of the open land off it, and says where the thin point is.
		this.pieces = List.of(SetPiece.at("wall", x, z, CrossingRoad.FOOT).sheer().add(new Plot(x + CrossingWall.WEST + 40, z - 330, x + CrossingWall.EAST - 40, z + 34).reaches(0, 370))
			.zone("thin", FEATHER_X, FEATHER - CrossingRoad.FOOT, FEATHER_Z).build());
	}

	/** Ground that is spoken for. Nothing is laid on it. */
	private static final class Plot extends Shape {
		private final Box box;

		Plot(int x0, int z0, int x1, int z1) {
			this.box = new Box(x0, 0, z0, x1, 0, z1);
		}

		@Override
		public Box plan() {
			return box;
		}

		@Override
		boolean locate(int x, int z, At at) {
			return false;
		}

		@Override
		double outside(int x, int z) {
			return 1;
		}
	}

	@Override
	public int seaLevel() {
		return CrossingRoad.LAKE;
	}

	@Override
	public List<SetPiece> pieces() {
		return pieces;
	}

	// how it lies

	/** Mountains with an edge on top: noise folded over, each fold finer than the last. */
	private static double ridges(long seed, double px, double pz) {
		double wx = px + 34 * at(seed + 1, px, pz, 180), wz = pz + 34 * at(seed + 2, px, pz, 180), sum = 0, much = 1, all = 0, size = 250, last = 1;
		for (int i = 0; i < 4; i++) {
			double n = 1 - Math.min(1, Math.abs(at(seed + 3 + i, wx, wz, size)) * 1.7);
			n *= n;
			sum += n * much * last;
			all += much;
			last = Math.min(1, 0.35 + n);
			much *= 0.5;
			size *= 0.47;
		}
		return Math.clamp(sum / all * 1.3, 0, 1);
	}

	/** How much of the valley a place is in: nought in the middle of it, one and more up on its sides. North is less than nought. */
	private double valley(double px, double pz) {
		double own = 1 - step(640, 1050, Math.hypot(px * 0.8, pz + 60));
		double v = own <= 0 ? 0 : own * Math.clamp((pz - 84 - 26 * Math.sin(px / 260)) / 235, -1.3, 1.3);
		return own >= 1 ? v : v + (1 - own) * 1.7 * at(seed + 71, px, pz, 620);
	}

	/** How far a place is outside the lake: under one is ice. */
	private static double lake(double px, double pz) {
		double a = Noise.mix(0, 1, 1) * (sq((px + 40) / 400) + sq((pz - 50) / 50)), b = sq((px + 335) / 185) + sq((pz - 122) / 92);
		return Math.min(a, b) + 0.16 * at(CrossingWall.ROCK + 80, px, pz, 40) + 0.05 * at(CrossingWall.ROCK + 81, px, pz, 11);
	}

	private static double sq(double v) {
		return v * v;
	}

	/** How much of the basin behind the saddle a place is in, from 0 to 1. */
	private static double basin(double px, double pz) {
		return step(-236, -290, pz) * step(-760, -600, pz) * (1 - step(250, 430, Math.abs(px + 40)));
	}

	/** The ice in the valley east of the lake: how thick it is over the ground. */
	private static double tongue(double px, double pz) {
		if (px < 380) {
			return 0;
		}
		double mid = 84 + 26 * Math.sin(px / 260), off = Math.abs(pz - mid) + 7 * at(CrossingWall.ROCK + 82, px, pz, 34), wide = 88 + (px - 430) * 0.05;
		double front = px - 452 - 16 * at(CrossingWall.ROCK + 83, pz, 0, 46) + sq(off / 44) * 9;
		if (off > wide || front < 0) {
			return 0;
		}
		double thick = Math.min(1, front / 12 + 0.55) * (30 + Math.min(44, front * 0.085)) * Math.sqrt(1 - sq(off / wide));
		// It breaks open across where it is bent, and it is bent in the middle.
		double row = (front + off * off * 0.006 + 8 * at(CrossingWall.ROCK + 100, px, pz, 34)) / 23, gap = Math.abs(row - Math.rint(row)) * 23;
		if (front > 16 && gap < 1.4 && at(CrossingWall.ROCK + 101, px, pz + Math.rint(row) * 77, 40) > -0.08) {
			thick = Math.max(2, thick - 15);
		}
		return thick;
	}

	/** Height and kind of the open land, without the wall. The height is where somebody's feet are. */
	private double open(double px, double pz) {
		double v = valley(px, pz), up = step(0.40, 1.12, Math.abs(v));
		double floor = -54 + 5 * at(CrossingWall.ROCK + 84, px, pz, 74) + 9 * step(0.2, 0.42, Math.abs(v));
		double y = up <= 0 ? floor : floor + up * (96 + 214 * ridges(CrossingWall.ROCK + 90, px, pz));
		double b = basin(px, pz);
		if (b > 0) {
			double far = Math.hypot(px - YARD_X, pz - YARD_Z), yard = step(98, 60, far);
			// The inn stands lower than the saddle, so that all of it is there at once for whoever comes over.
			double high = 289 - 14 * step(180, 70, far) - 0.045 * Math.max(0, far - 60) + 7 * at(CrossingWall.ROCK + 85, px, pz, 96) + 2.4 * at(CrossingWall.ROCK + 86, px, pz, 27);
			y = mix(y, mix(high, YARD, yard), b);
		}
		y += tongue(px, pz);
		double l = lake(px, pz);
		if (l < 1.7) {
			y = mix(CrossingRoad.FOOT, y, step(1, 1.7, l));
		}
		double door = Math.hypot(px - ARRIVAL_X, (pz - ARRIVAL_Z - 8) * 1.1);
		return Math.min(316.5, door < 60 ? mix(-57, y, step(30, 60, door)) : y);
	}

	/** Behind the ridge the snow goes down to whatever lies there. */
	private double behind(CrossingWall.Slice s, double px, double pz) {
		double d = s.back - pz;
		return mix(s.ridge - 0.1 * d, open(px, pz), step(4, 92, d));
	}

	/** Where somebody's feet are on open ground here. */
	private double feet(int px, int pz) {
		double x = px + 0.5, z = pz + 0.5, much = CrossingWall.much(x);
		if (much <= 0) {
			return open(x, z);
		}
		CrossingRoad.Spot spot = CrossingRoad.near(x, z, CrossingRoad.HALF);
		if (spot != null) {
			return spot.y();
		}
		int bend = CrossingWall.plateauAt(px, pz);
		if (bend >= 0) {
			return CrossingRoad.BENDS[bend];
		}
		CrossingWall.Slice s = CrossingWall.slice(px);
		double y = z < s.back ? behind(s, x, z) : z > s.foot ? open(x, z) : rock(s, z);
		return much >= 1 ? y : Math.max(open(x, z), y);
	}

	/** The top of the rock of the wall in a column. */
	private static double rock(CrossingWall.Slice s, double z) {
		for (int y = (int) Math.min(CrossingWall.HIGH - 1, s.ridge); y > CrossingWall.LOW; y--) {
			if (s.at(y) >= z) {
				return y + 1;
			}
		}
		return CrossingRoad.FOOT;
	}

	@Override
	public int surface(int wx, int wz) {
		return (int) Math.floor(feet(wx - x, wz - z) + 0.02) - 1;
	}

	@Override
	public int biome(int wx, int wz) {
		int px = wx - x, pz = wz - z;
		if (px > CrossingWall.WEST + 60 && px < CrossingWall.EAST - 60) {
			CrossingWall.Slice s = CrossingWall.slice(px);
			if (pz < s.foot && pz > s.back) {
				return WALL;
			}
		}
		if (lake(px, pz) < 1.05) {
			return LAKE;
		}
		if (tongue(px, pz) > 4) {
			return ICE;
		}
		double y = feet(px, pz);
		return y > 60 ? SNOWS : WOODS;
	}

	/** Nothing is put on the road, on the lake or in the yard of the inn. */
	@Override
	public double minds(int wx, int wz, int half) {
		int px = wx - x, pz = wz - z;
		if (Math.hypot(px - YARD_X, pz - YARD_Z) < 92 + half || Math.abs(px - YARD_X) < 26 + half && pz > YARD_Z && pz < 0 || Math.hypot(px - ARRIVAL_X, pz - ARRIVAL_Z) < 46 + half) {
			return 1000;
		}
		return lake(px, pz) < 1.6 || lake(px - half, pz) < 1.3 || lake(px + half, pz) < 1.3 || lake(px, pz - half) < 1.3 || lake(px, pz + half) < 1.3 || tongue(px, pz) > 2 ? 1000 : 0;
	}

	// laying it

	@Override
	public void column(Column c) {
		lay(c);
		works.lay(c, c.x - x, c.z - z);
	}

	private void lay(Column c) {
		int px = c.x - x, pz = c.z - z;
		double cx = px + 0.5, cz = pz + 0.5, much = CrossingWall.much(cx);
		c.set(c.minY, bed);
		if (much > 0) {
			CrossingWall.Slice s = CrossingWall.slice(px);
			CrossingRoad.Spot spot = CrossingRoad.near(cx, cz, CrossingRoad.HALF);
			int bend = CrossingWall.plateauAt(px, pz);
			if (cz <= s.foot && cz >= s.back && (much >= 1 || rock(s, cz) > open(cx, cz)) || spot != null && spot.s() > 0 || bend >= 0) {
				face(c, s, px, pz, spot, bend);
				return;
			}
		}
		if (lake(cx, cz) < 1) {
			frozen(c, px, pz);
			return;
		}
		ground(c, px, pz, feet(px, pz));
	}

	/** The rock of the wall with the road in it. */
	private void face(Column c, CrossingWall.Slice s, int px, int pz, CrossingRoad.Spot spot, int bend) {
		double cz = pz + 0.5, road = spot != null && spot.s() > 0 ? spot.y() : bend >= 0 ? CrossingRoad.BENDS[bend] : -1e9;
		boolean over = spot != null && spot.s() > CrossingRoad.rampTo(5);
		int cover = 0;
		for (int y = Math.min(c.maxY, (int) Math.ceil(s.ridge)); y > c.minY; y--) {
			boolean solid;
			if (road > -1e8 && y + 1 > road + 0.01) {
				solid = !over && y > road + 2 && s.at(y) >= cz;
			} else {
				solid = road > -1e8 || s.at(y) >= cz;
			}
			if (!solid) {
				cover = 0;
				continue;
			}
			cover++;
			double out = s.at(y) - cz;
			c.set(y, stuff(s, px, y, pz, cover, out));
		}
		if (road > -1e8) {
			bed(c, px, pz, road);
		} else if (cover == 0) {
			return;
		}
	}

	private BlockState stuff(CrossingWall.Slice s, int px, int y, int pz, int cover, double out) {
		int i = Math.clamp(y - CrossingWall.LOW, 0, s.look.length - 1);
		byte look = s.look[i];
		// High up the wind has swept the rock and only leaves snow here and there on it.
		boolean swept = s.storey[i] == 6 && look <= CrossingWall.WARM;
		if (cover <= 2 && look != CrossingWall.BLUE && (!swept || cover == 1 && at(CrossingWall.ROCK + 96, px, pz + y * 3, 3) > 0.22)) {
			return snow;
		}
		if (cover < 16 && look != CrossingWall.BLUE && look != CrossingWall.ICE) {
			BlockState ore = vein(px, y, pz);
			if (ore != null) {
				return ore;
			}
		}
		if (out > 2.5 && cover > 3) {
			return p.stone;
		}
		return switch (look) {
			case CrossingWall.SLATE -> p.slate;
			case CrossingWall.WARM -> p.warm;
			case CrossingWall.ICE -> packed;
			case CrossingWall.BLUE -> blue;
			case CrossingWall.WHITE -> snow;
			case CrossingWall.RIME -> p.rime;
			default -> p.stone;
		};
	}

	/** A lump of ore in the rock of the wall, in about one of every six cubes of nine blocks. Silver begins half way up and tusk near the top. */
	private BlockState vein(int px, int y, int pz) {
		int cx = Math.floorDiv(px, 9), cy = Math.floorDiv(y, 9), cz = Math.floorDiv(pz, 9);
		long h = Noise.hash(CrossingWall.ROCK + 120 + cy * 31L, cx, cz);
		if ((h & 1023) > 165) {
			return null;
		}
		int dx = px - cx * 9 - 2 - (int) (h >> 12 & 3), dy = y - cy * 9 - 2 - (int) (h >> 16 & 3), dz = pz - cz * 9 - 2 - (int) (h >> 20 & 3);
		if (dx * dx + dy * dy * 1.4 + dz * dz > 2.2 + (h >> 24 & 3)) {
			return null;
		}
		int which = (int) (h >> 28 & 15);
		return p.ores[y > 190 && which < 2 ? 3 : y > 60 && which < 6 ? 2 : which < 11 ? 1 : 0];
	}

	/** The road itself: old snow on rock, trodden hard, and a skin of it in eighths of a block so that the slope is smooth. */
	private void bed(Column c, int px, int pz, double road) {
		int full = (int) Math.floor(road + 0.03), eighths = (int) Math.round((road - full) * 8);
		if (eighths >= 8) {
			full++;
			eighths = 0;
		}
		c.fill(full - 3, full - 2, p.firn);
		c.set(full - 1, p.trod);
		if (print(px, pz) && !c.solid(full)) {
			// A board leaves a slot. It is as long as a foot and as wide as a hand.
			if (eighths >= 3) {
				c.set(full, eighths == 3 ? air : layers[eighths - 3]);
			} else {
				c.set(full - 1, layers[5 + eighths]);
			}
			return;
		}
		if (eighths > 0 && !c.solid(full)) {
			c.set(full, layers[eighths]);
		}
	}

	/** Whether one of the elephants has put a foot on this spot of the road. They have gone this way for so long that it is hard to find one where none has. */
	private static boolean print(int px, int pz) {
		CrossingRoad.Spot spot = CrossingRoad.near(px + 0.5, pz + 0.5, 7.5);
		if (spot == null || spot.s() < 8 || spot.s() > CrossingRoad.rampTo(4) - 60) {
			return false;
		}
		double side = Math.abs(spot.v());
		int track = side > 1.15 && side < 2.25 ? 0 : side > 4.95 && side < 6.05 ? 1 : -1;
		if (track < 0) {
			return false;
		}
		double row = spot.s() / Elephant.STRIDE + (track == 0 ? 0.31 : 0) + (spot.v() > 0 ? 0.47 : 0), in = (row - Math.floor(row)) * Elephant.STRIDE;
		long h = Noise.hash(CrossingWall.ROCK + 130 + track, (int) Math.floor(row), spot.v() > 0 ? 1 : 0);
		return (h & 7) < 5 && Math.abs(in - 6 - (h >> 8 & 3)) < 2.6;
	}

	private void frozen(Column c, int px, int pz) {
		c.fill(c.minY + 1, CrossingRoad.LAKE - 3, gravel);
		c.fill(CrossingRoad.LAKE - 2, CrossingRoad.LAKE - 1, water);
		double line = Math.abs(at(CrossingWall.ROCK + 87, px, pz, 31)), fine = Math.abs(at(CrossingWall.ROCK + 88, px, pz, 13));
		c.set(CrossingRoad.LAKE, line < 0.035 || fine < 0.03 ? packed : ice);
		if (at(CrossingWall.ROCK + 89, px, pz, 22) > 0.38) {
			c.set(CrossingRoad.LAKE, snow);
		}
	}

	private void ground(Column c, int px, int pz, double feet) {
		int full = (int) Math.floor(feet + 0.03), eighths = (int) Math.round((feet - full) * 8);
		if (eighths >= 8) {
			full++;
			eighths = 0;
		}
		double steep = Math.max(Math.abs(feet(px + 2, pz) - feet), Math.abs(feet(px, pz + 2) - feet)) / 2, fine = at(CrossingWall.ROCK + 95, px, pz, 9);
		boolean glacier = tongue(px + 0.5, pz + 0.5) > 2;
		double thick = tongue(px + 0.5, pz + 0.5);
		boolean bare = steep + 0.45 * fine > 1.5;
		for (int y = c.minY + 1; y < full; y++) {
			int down = full - 1 - y;
			BlockState b;
			if (glacier && down < thick) {
				b = down < 2 && !bare ? snow : Math.floorMod(y + (int) (3 * fine), 7) < 2 ? blue : packed;
			} else if (down < (bare ? 0 : 3) || bare && at(CrossingWall.ROCK + 97, px + 0.35 * y, pz - 0.35 * y, 17) + 0.5 * at(CrossingWall.ROCK + 98, px - pz, y * 0.5, 8) > 0.10 + 0.12 * (steep - 1.5)) {
				b = snow;
			} else {
				double band = at(CrossingWall.ROCK + 63, y - 0.26 * px + 0.2 * pz, 0.13 * px, 17);
				b = band > 0.4 ? p.slate : at(CrossingWall.ROCK + 64, px + pz * 0.5, y, 90) > 0.32 ? p.warm : bare && fine > 0.3 ? p.rime : p.stone;
			}
			c.set(y, b);
		}
		if (eighths > 0 && !bare) {
			c.set(full, layers[eighths]);
		}
	}

	// what grows and lies about

	private final BlockState trunk = b("spruce_log"), needles = b("spruce_leaves[persistent=true]"), lying = b("spruce_log[axis=x]");

	@Override
	public void dress(Dresser d) {
		d.scatter(5.5, WOODS, (wx, y, wz) -> {
			int px = wx - x, pz = wz - z;
			double door = Math.hypot(px - ARRIVAL_X, pz - ARRIVAL_Z);
			// They stand in groves, well off the shore and out of the way of whoever has just come in.
			if (door < 40 || lake(px, pz) < 1.35 || at(seed + 5, wx, wz, 52) < -0.12 || steep(px, pz) > 1.5) {
				return;
			}
			spruce(d, wx, y, wz, 8 + d.random.nextInt(12));
		});
		d.scatter(0.5, WOODS, (wx, y, wz) -> {
			if (Math.hypot(wx - x - ARRIVAL_X, wz - z - ARRIVAL_Z) > 24 && lake(wx - x, wz - z) > 1.1) {
				boulder(d, wx, y, wz, 1.4 + d.random.nextDouble() * 2.6);
			}
		});
		d.scatter(0.10, WOODS, (wx, y, wz) -> {
			if (lake(wx - x, wz - z) > 1.2 && steep(wx - x, wz - z) < 0.5) {
				// One that came down with the snow of some other year.
				for (int i = 0; i < 6; i++) {
					if (d.reaches(wx + i, wz) && d.get(wx + i, y + 1, wz).isAir()) {
						d.set(wx + i, y, wz, lying);
						d.set(wx + i, y + 1, wz, layers[2 + d.random.nextInt(3)]);
					}
				}
			}
		});
		d.scatter(0.55, SNOWS, (wx, y, wz) -> {
			if (y < 108 && steep(wx - x, wz - z) < 1.6 && at(seed + 6, wx, wz, 40) > 0) {
				spruce(d, wx, y, wz, 4 + d.random.nextInt(5));
			}
		});
		d.scatter(0.22, SNOWS, (wx, y, wz) -> {
			if (minds(wx, wz, 4) == 0 && steep(wx - x, wz - z) < 2) {
				boulder(d, wx, y, wz, 1.2 + d.random.nextDouble() * 2.2);
			}
		});
		d.scatter(1.1, ICE, (wx, y, wz) -> {
			double thick = tongue(wx - x + 0.5, wz - z + 0.5);
			if (thick > 3 && thick < 34 || d.random.nextInt(5) == 0) {
				// Blocks of the glacier that have broken off its edge and stand up in it.
				double high = 2 + d.random.nextDouble() * 5;
				d.blob(wx, y + high * 0.3, wz, 1.2 + d.random.nextDouble(), high, 1.2 + d.random.nextDouble(), 0.35, false, d.random.nextInt(3) == 0 ? blue : packed);
			}
		});
	}

	private double steep(int px, int pz) {
		double here = feet(px, pz);
		return Math.max(Math.abs(feet(px + 3, pz) - here), Math.abs(feet(px, pz + 3) - here)) / 3;
	}

	/** A spruce under a winter's snow. Its boughs hang in steps and each carries its own load. */
	private void spruce(Dresser d, int wx, int y, int wz, int high) {
		d.post(wx, y, wz, high, trunk);
		double wide = 1.6 + high * 0.17;
		java.util.Set<BlockPos> boughs = new java.util.HashSet<>();
		for (int up = high > 7 ? 2 : 1; up <= high + 1; up++) {
			double t = (up - 1.0) / high, r = (1 - t) * wide * (0.62 + 0.38 * ((high - up) % 3) / 2.0) + 0.35;
			int reach = (int) Math.ceil(r);
			for (int dx = -reach; dx <= reach; dx++) {
				for (int dz = -reach; dz <= reach; dz++) {
					if (dx * dx + dz * dz <= r * r + 0.3 && (dx != 0 || dz != 0 || up > high - 1)) {
						boughs.add(new BlockPos(wx + dx, y + up, wz + dz));
					}
				}
			}
		}
		for (BlockPos bough : boughs) {
			d.soft(bough.getX(), bough.getY(), bough.getZ(), needles);
		}
		for (BlockPos bough : boughs) {
			BlockPos over = bough.above();
			if (!boughs.contains(over) && d.reaches(over.getX(), over.getZ()) && d.get(over.getX(), over.getY(), over.getZ()).isAir() && d.get(bough.getX(), bough.getY(), bough.getZ()) == needles) {
				d.set(over.getX(), over.getY(), over.getZ(), layers[1 + d.random.nextInt(4)]);
			}
		}
	}

	/** A piece of the mountain that has come down, with snow on its head. */
	private void boulder(Dresser d, int wx, int y, int wz, double r) {
		BlockState rock = d.random.nextInt(3) == 0 ? p.slate : d.random.nextInt(3) == 0 ? p.warm : p.stone;
		d.blob(wx + 0.5, y + r * 0.25, wz + 0.5, r, r * 0.85, r, 0.2, false, rock);
		int reach = (int) Math.ceil(r);
		for (int dx = -reach; dx <= reach; dx++) {
			for (int dz = -reach; dz <= reach; dz++) {
				for (int up = reach + 1; up > 0; up--) {
					if (d.reaches(wx + dx, wz + dz) && d.get(wx + dx, y + up - 1, wz + dz) == rock && d.get(wx + dx, y + up, wz + dz).isAir()) {
						d.set(wx + dx, y + up, wz + dz, layers[2 + d.random.nextInt(4)]);
						break;
					}
				}
			}
		}
	}
}
