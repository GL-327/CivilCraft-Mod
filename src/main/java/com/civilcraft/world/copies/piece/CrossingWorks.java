package com.civilcraft.world.copies.piece;

import static com.civilcraft.world.copies.land.Noise.at;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CrossCollisionBlock;
import net.minecraft.world.level.block.FenceBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.Vec3;

/**
 * What stands on the great wall of E12 besides rock and snow: the broken edge of the road with its stakes and lamps, the sheds somebody can wait
 * in while the snow comes down, the landings from which one steps over on to a castle, the hollows in the hanging ice with the ore in them and a
 * stone for every thousand blocks. The wall is the same in every world and so is this. It is drawn once, counted from the middle of the wall.
 */
public final class CrossingWorks {
	/** Something that has to be written on or filled when somebody comes near: a sign, a barrel or a stand for a book. */
	public record Nook(BlockPos at, String kind, List<String> lines) {
	}

	/** A roof over a piece of the road's inner side: the ramp, its low corner and its high one. */
	public record Shed(int ramp, BlockPos low, BlockPos high) {
		public boolean covers(double x, double y, double z) {
			return x >= low.getX() && x <= high.getX() + 1 && y >= low.getY() - 1 && y <= high.getY() + 1 && z >= low.getZ() && z <= high.getZ() + 1;
		}
	}

	/** A pier of wood out to where the castles go by: which ramp it stands on, its middle from west to east, its floor and where it ends. */
	public record Landing(int ramp, int x, int floor, int from, int to) {
	}

	private record Put(int y, BlockState state) {
	}

	private static final Put[] NONE = {};
	private final CrossingLand.Palette p;
	private final Map<Long, BlockState> drawn = new HashMap<>();
	private final Map<Long, Put[]> columns = new HashMap<>();
	private final List<BlockPos> lamps = new ArrayList<>();
	private final int stakes;
	private final List<Nook> nooks = new ArrayList<>();
	private final List<Shed> sheds = new ArrayList<>();
	private final List<Landing> landings = new ArrayList<>();
	private final BlockState air = Blocks.AIR.defaultBlockState(), post = Blk.of("dark_oak_fence"), pole = Blk.of("spruce_fence"), red = Blk.of("red_nether_brick_wall"), lamp = Blk.of("lantern"),
		hung = Blk.of("lantern[hanging=true]"), planks = Blk.of("spruce_planks"), log = Blk.of("stripped_spruce_log"), beamZ = Blk.of("stripped_spruce_log[axis=z]"), beamX = Blk.of("stripped_spruce_log[axis=x]"),
		thin = Blk.of("snow[layers=2]"), snow = Blk.of("snow_block"), kerb = Blk.of("cobbled_deepslate");

	CrossingWorks(CrossingLand.Palette palette) {
		this.p = palette;
		edge();
		top();
		roofs();
		piers();
		hollows();
		stones();
		feather();
		bracket();
		join();
		Map<Long, List<Put>> all = new HashMap<>();
		drawn.forEach((at, state) -> all.computeIfAbsent(key(BlockPos.getX(at), BlockPos.getZ(at)), k -> new ArrayList<>()).add(new Put(BlockPos.getY(at), state)));
		all.forEach((key, list) -> {
			Put[] puts = list.toArray(NONE);
			Arrays.sort(puts, (a, b) -> a.y - b.y);
			columns.put(key, puts);
		});
		stakes = (int) drawn.values().stream().filter(state -> state.is(red.getBlock())).count();
		lamps.removeIf(at -> !drawn.getOrDefault(at.asLong(), air).is(lamp.getBlock()));
		drawn.clear();
	}

	private static long key(int px, int pz) {
		return (long) px << 32 | pz & 0xFFFFFFFFL;
	}

	/** Puts what stands in a column over the land that has been laid there. */
	void lay(Column c, int px, int pz) {
		for (Put put : columns.getOrDefault(key(px, pz), NONE)) {
			c.set(put.y, put.state);
		}
	}

	/** Every lamp of the road, for the picture of the wall. */
	public List<BlockPos> lamps() {
		return lamps;
	}

	/** How many stakes with a red head there are. The lengthsman knows. */
	public int stakes() {
		return stakes;
	}

	public List<Nook> nooks() {
		return nooks;
	}

	public List<Shed> sheds() {
		return sheds;
	}

	public List<Landing> landings() {
		return landings;
	}

	/** Whether a roof of wood is over somebody on the road. */
	public boolean sheltered(double px, double y, double pz) {
		for (Shed shed : sheds) {
			if (shed.covers(px, y, pz)) {
				return true;
			}
		}
		return false;
	}

	// drawing

	private void set(int x, int y, int z, BlockState state) {
		drawn.put(BlockPos.asLong(x, y, z), state);
	}

	private void fill(int x0, int y0, int z0, int x1, int y1, int z1, BlockState state) {
		for (int x = Math.min(x0, x1); x <= Math.max(x0, x1); x++) {
			for (int y = Math.min(y0, y1); y <= Math.max(y0, y1); y++) {
				for (int z = Math.min(z0, z1); z <= Math.max(z0, z1); z++) {
					set(x, y, z, state);
				}
			}
		}
	}

	/** Fences reach out to each other and to whatever is solid beside them. */
	private void join() {
		Map<Direction, BooleanProperty> sides = Map.of(Direction.NORTH, CrossCollisionBlock.NORTH, Direction.SOUTH, CrossCollisionBlock.SOUTH, Direction.EAST, CrossCollisionBlock.EAST, Direction.WEST, CrossCollisionBlock.WEST);
		drawn.replaceAll((at, state) -> {
			if (!(state.getBlock() instanceof FenceBlock)) {
				return state;
			}
			BlockPos pos = BlockPos.of(at);
			for (Map.Entry<Direction, BooleanProperty> side : sides.entrySet()) {
				BlockState beside = drawn.get(pos.relative(side.getKey()).asLong());
				state = state.setValue(side.getValue(), beside != null && (beside.getBlock() instanceof FenceBlock || beside.isSolidRender()));
			}
			return state;
		});
	}

	/** The first free block over the road at a place on it. */
	private static int over(double road) {
		return (int) Math.floor(road + 0.03);
	}

	/** How near a place on a ramp is to one of the gullies the snow comes down in. */
	private static double gully(int ramp, double px) {
		double best = 1e9;
		for (int n = -3; n <= 2; n++) {
			best = Math.min(best, Math.abs(px - CrossingRoad.gully(n, ramp)));
		}
		return best;
	}

	// the edge of the road

	/** Stones along the drop, gone in places, with a stake or a lamp every fourteen blocks. Where the snow comes down everything is gone. */
	private void edge() {
		for (int level = 0; level < 6; level++) {
			boolean east = level % 2 == 0;
			int from = (int) Math.floor(CrossingRoad.at(CrossingRoad.rampFrom(level)).x), to = level < 5 ? CrossingRoad.ENDS[level] + (east ? 61 : -61) : CrossingRoad.PASS, before = Integer.MIN_VALUE, count = level * 2;
			double run = 0;
			for (int px = from; px != to; px += east ? 1 : -1) {
				double[] rim = CrossingWall.rim(level, px);
				if (rim == null || rim[0] < CrossingRoad.FOOT + 1.4) {
					continue;
				}
				int z = (int) Math.floor(rim[1] - 0.52), y = over(rim[0]), step = before == Integer.MIN_VALUE ? 0 : Integer.signum(z - before);
				boolean swept = gully(level, px) < 9;
				for (int at = before == Integer.MIN_VALUE ? z : before + step; ; at += step) {
					run++;
					if (!swept && at(CrossingWall.ROCK + 110, px + at * 0.7, level * 90, 9) > -0.16) {
						set(px, y, at, at(CrossingWall.ROCK + 111, px, at, 5) > 0.1 ? kerb : p.slate());
						if (at(CrossingWall.ROCK + 112, px, at, 4) > 0) {
							set(px, y + 1, at, thin);
						}
					}
					if (run >= 14) {
						run = 0;
						count++;
						if (!swept) {
							stake(px, y, at, count, -1);
						}
					}
					if (at == z || step == 0) {
						break;
					}
				}
				before = z;
			}
		}
	}

	/** Every fourth is a lamp on an arm over the road, high enough not to melt it. The others show where the road ends when it has snowed. */
	private void stake(int x, int y, int z, int count, int inward) {
		if (!CrossingLane.free(x, y + 1, z + inward, x, y + 5, z)) {
			return;
		}
		if (count % 4 == 0) {
			set(x, y, z, kerb);
			fill(x, y + 1, z, x, y + 5, z, post);
			set(x, y + 5, z + inward, post);
			set(x, y + 4, z + inward, hung);
			lamps.add(new BlockPos(x, y + 4, z + inward));
		} else {
			fill(x, y, z, x, y + 1, z, pole);
			set(x, y + 2, z, red);
		}
	}

	/** Round the last turn and over the saddle there is snow on both sides of the road and stakes on both sides as well. */
	private void top() {
		int count = 0;
		for (double s = CrossingRoad.rampTo(5) + 10; s < CrossingRoad.OVER - 4; s += 13) {
			count++;
			for (int side = -1; side <= 1; side += 2) {
				if (side > 0 && s < CrossingRoad.LONG - 60) {
					continue;
				}
				var at = CrossingRoad.at(s, side * 11.4);
				int x = (int) Math.floor(at.x), z = (int) Math.floor(at.z), y = over(at.y);
				if (!CrossingLane.free(x - 1, y + 1, z - 1, x + 1, y + 5, z + 1)) {
					continue;
				}
				if (count % 3 == 0) {
					set(x, y, z, kerb);
					fill(x, y + 1, z, x, y + 5, z, post);
					int in = Math.abs(Math.cos(CrossingRoad.heading(s))) > 0.7 ? 0 : side;
					int ax = x + (in == 0 ? 0 : (int) Math.signum(CrossingRoad.at(s).x - at.x)), az = z + (in == 0 ? (int) Math.signum(CrossingRoad.at(s).z - at.z) : 0);
					set(ax, y + 5, az, post);
					set(ax, y + 4, az, hung);
					lamps.add(new BlockPos(ax, y + 4, az));
				} else {
					fill(x, y, z, x, y + 1, z, pole);
					set(x, y + 2, z, red);
				}
			}
		}
	}

	// somewhere to wait

	private static final String[][] WAIT = {{"If it roars,", "come in."}, {"Stay in till", "it is quiet.", "Then count", "to ten."}, {"Wood by the", "last man in."}, {"The big ones", "do not stop", "for snow.", "You do."}, {"Fire is out", "of the inn's", "own pocket."},
		{"Do not follow", "it down."}, {"Sit. Everybody", "sits here once."}};

	/** Beside every gully there is a roof against the rock with a fire under it. The snow goes over the top. */
	private void roofs() {
		int count = 0;
		for (int ramp = 0; ramp < 6; ramp++) {
			double a = CrossingRoad.at(CrossingRoad.rampFrom(ramp)).x, b = CrossingRoad.at(CrossingRoad.rampTo(ramp)).x;
			for (int n = -3; n <= 2; n++) {
				// Below the gully on one ramp and above it on the next, as near as the elephants leave room for it.
				for (int i = 0; i < 4 * 16; i++) {
					int x = (int) Math.round(CrossingRoad.gully(n, ramp)) + (ramp % 2 == 0 ? -1 : 1) * (21 + i % 16), deep = 1 + i / 16;
					if (x < Math.min(a, b) + 14 || x > Math.max(a, b) - 14) {
						continue;
					}
					int y = over(CrossingRoad.high(CrossingRoad.across(ramp, x + 0.5))), back = (int) Math.floor(CrossingWall.inner(ramp, x + 0.5)) - deep;
					if (CrossingLane.free(x - 6, y - 1, back, x + 6, y + 6, back + 6)) {
						shed(ramp, x, y, back, WAIT[count++ % WAIT.length]);
						break;
					}
				}
			}
		}
	}

	private void shed(int ramp, int x, int y, int back, String[] says) {
		int front = back + 5;
		BlockState eaves = Blk.of("spruce_slab[type=bottom]"), high = Blk.of("spruce_slab[type=top]");
		fill(x - 5, y, back, x + 5, y + 4, front - 1, air);
		fill(x - 5, y - 1, back, x + 5, y - 1, front, planks);
		fill(x - 5, y - 2, back, x + 5, y - 2, front, p.stone());
		fill(x - 5, y, back - 1, x + 5, y + 4, back - 1, kerb);
		for (int dx = -6; dx <= 6; dx++) {
			// Where the rock comes further out than the posts it is taken away as far as the road.
			for (int z = front + 1; z + 0.5 < CrossingWall.inner(ramp, x + dx + 0.5); z++) {
				fill(x + dx, y, z, x + dx, y + 4, z, air);
			}
		}
		for (int side = -5; side <= 5; side += 5) {
			fill(x + side, y, front, x + side, y + 2, front, log);
			set(x + side, y, back, log);
			set(x + side, y + 1, back, log);
			set(x + side, y + 2, back, log);
			fill(x + side, y + 3, back, x + side, y + 3, front, beamZ);
		}
		fill(x - 6, y + 3, front, x + 6, y + 3, front, beamX);
		// The roof goes on where the rock leaves off, so that the snow runs over it.
		fill(x - 6, y + 4, front - 1, x + 6, y + 4, front, planks);
		fill(x - 6, y + 4, front + 1, x + 6, y + 4, front + 1, eaves);
		fill(x - 6, y + 4, back, x + 6, y + 4, front - 2, planks);
		fill(x - 6, y + 5, back, x + 6, y + 5, front - 1, snow);
		fill(x - 6, y + 6, back - 1, x + 6, y + 6, back + 1, snow);
		for (int dx = -6; dx <= 6; dx++) {
			set(x + dx, y + 5, front, Blk.of("snow[layers=" + (3 + Math.floorMod(dx * 5 + x, 5)) + "]"));
		}
		for (int side = -1; side <= 1; side += 2) {
			// The two short sides are half closed against the wind.
			fill(x + side * 5, y, back + 1, x + side * 5, y + 2, back + 2, planks);
			set(x + side * 5, y + 1, back + 2, Blk.of("spruce_trapdoor[facing=" + (side < 0 ? "east" : "west") + ",half=bottom,open=true]"));
		}
		set(x, y - 1, back, Blk.of("cobbled_deepslate"));
		set(x, y, back, Blk.of("campfire[facing=south,lit=true]"));
		set(x - 3, y, back, Blk.of("spruce_stairs[facing=north]"));
		set(x - 2, y, back, Blk.of("spruce_stairs[facing=north]"));
		set(x + 2, y, back, Blk.of("barrel[facing=up]"));
		set(x + 3, y, back, beamX);
		set(x + 3, y + 1, back, beamX);
		set(x + 4, y, back, beamX);
		set(x - 5, y + 1, front + 1, Blk.of("spruce_wall_sign[facing=south]"));
		nooks.add(new Nook(new BlockPos(x - 5, y + 1, front + 1), "sign", List.of(says)));
		nooks.add(new Nook(new BlockPos(x + 2, y, back), "crossing_shed", List.of()));
		sheds.add(new Shed(ramp, new BlockPos(x - 5, y, back), new BlockPos(x + 5, y + 3, front)));
	}

	// the landings

	/** Five piers of wood, each on the edge of one ramp and as high as the walls of the castles that go by on the ramp below. */
	private void piers() {
		for (int low = 0; low < 5; low++) {
			double a = CrossingRoad.at(CrossingRoad.rampFrom(low)).x, b = CrossingRoad.at(CrossingRoad.rampTo(low)).x, c = CrossingRoad.at(CrossingRoad.rampFrom(low + 1)).x, d = CrossingRoad.at(CrossingRoad.rampTo(low + 1)).x;
			int from = (int) Math.max(Math.min(a, b), Math.min(c, d)) + 20, to = (int) Math.min(Math.max(a, b), Math.max(c, d)) - 20, best = Integer.MIN_VALUE;
			double least = 1e9;
			for (int x = from; x <= to; x++) {
				double apart = Math.floor(CrossingRoad.high(CrossingRoad.across(low + 1, x + 0.5)) + 0.03) - CrossingRoad.high(CrossingRoad.across(low, x + 0.5)) - ElephantCastle.WALK - 0.4, worse = Math.abs(apart) + (gully(low + 1, x) < 24 || gully(low, x) < 14 ? 6 : 0);
				if (worse < least) {
					least = worse;
					best = x;
				}
			}
			if (least < 2.5) {
				landing(low, best);
			}
		}
	}

	/** How far a landing may go out before a castle on the ramp below takes it with it. */
	private static int end(int low, int x) {
		return (int) Math.floor(CrossingLane.inner(low, x, 1) - 1.3);
	}

	private void landing(int low, int x) {
		int y = over(CrossingRoad.high(CrossingRoad.across(low + 1, x + 0.5))), from = (int) Math.floor(CrossingWall.rim(low + 1, x)[1]) - 3, to = end(low, x);
		for (int dx = -2; dx <= 2; dx++) {
			// Its end is cut along the way the castles go.
			int last = end(low, x + dx);
			for (int z = from; z <= last; z++) {
				set(x + dx, y - 1, z, Math.abs(dx) == 2 ? beamZ : Math.floorMod(z, 5) == 0 ? beamX : planks);
				for (int up = 0; up < 4; up++) {
					set(x + dx, y + up, z, air);
				}
				if (Math.abs(dx) == 2 && z > from + 2 && z < last) {
					set(x + dx, y, z, pole);
				}
			}
		}
		for (int side = -1; side <= 1; side += 2) {
			// Two struts from the rock carry it, and a second pair between them.
			for (int[] leg : new int[][] {{to - 3, 15}, {(from + to) / 2, 9}}) {
				int top = leg[0], z = top;
				for (int down = 2; down < leg[1] + 8; down++) {
					z = top - (int) Math.round((down - 2) * 0.85);
					set(x + side * 2, y - down, z, log);
					set(x + side * 2, y - down, z - 1, log);
					if (CrossingWall.slice(x + side * 2).at(y - down) >= z) {
						break;
					}
				}
			}
			// The end is open. A lamp stands at each corner of it.
			int last = end(low, x + side * 2);
			fill(x + side * 2, y, last, x + side * 2, y + 3, last, post);
			set(x + side * 2, y + 4, last, lamp);
			lamps.add(new BlockPos(x + side * 2, y + 4, last));
		}
		fill(x - 1, y - 2, to - 3, x + 1, y - 2, to - 3, beamX);
		fill(x - 1, y - 2, (from + to) / 2, x + 1, y - 2, (from + to) / 2, beamX);
		int back = from + 2;
		set(x - 2, y, back, log);
		set(x - 2, y + 1, back, log);
		set(x - 2, y + 1, back - 1, Blk.of("spruce_wall_sign[facing=north]"));
		nooks.add(new Nook(new BlockPos(x - 2, y + 1, back - 1), "sign", List.of("Landing " + (low + 1), "He does not", "stop. Step over", "when he is here.")));
		set(x + 2, y, back, log);
		set(x + 2, y + 1, back, Blk.of("bell[attachment=floor,facing=east]"));
		set(x + 1, y, from + 4, Blk.of("barrel[facing=up]"));
		nooks.add(new Nook(new BlockPos(x + 1, y, from + 4), "crossing_shed", List.of()));
		landings.add(new Landing(low + 1, x, y, from, to));
	}

	// the hollows in the ice

	/** A room in each nose of ice, open to the road, with ore frozen into its walls. A mast with a ladder goes down from it and ends over somebody's head. */
	private void hollows() {
		for (CrossingWall.Nose nose : CrossingWall.noses()) {
			Random r = new Random(CrossingWall.ROCK * 31 + nose.x());
			int f = nose.floor(), middle = (int) Math.floor(nose.lip(nose.x()) - 0.3), back = middle - 13;
			for (int dx = -9; dx <= 9; dx++) {
				double round = Math.sqrt(1 - dx * dx / 100.0);
				int front = (int) Math.floor(nose.lip(nose.x() + dx) - 0.3);
				int deep = (int) Math.round(front - 13 * Math.max(0.35, round)), roof = f + (int) Math.round(6.4 * round);
				for (int z = deep; z <= front + 2; z++) {
					for (int y = f; y <= roof - (z < deep + 2 ? 1 : 0); y++) {
						set(nose.x() + dx, y, z, air);
					}
					if (z <= front) {
						// Hard old snow. Nobody would keep their feet on the ice up here.
						set(nose.x() + dx, f - 1, z, p.firn());
						if (r.nextInt(7) == 0 && z > deep) {
							set(nose.x() + dx, f, z, thin);
						}
					}
				}
			}
			// Teeth in the mouth of it, and two that have grown down to the floor.
			for (int dx = -8; dx <= 8; dx++) {
				int roof = f + (int) Math.round(6.4 * Math.sqrt(1 - dx * dx / 100.0)), tooth = Math.abs(dx) == 5 ? 9 : 1 + r.nextInt(3);
				int front = (int) Math.floor(nose.lip(nose.x() + dx) - 0.3);
				for (int y = roof; y > roof - tooth && y >= f; y--) {
					set(nose.x() + dx, y, front - 1, r.nextInt(4) == 0 ? Blk.of("blue_ice") : Blk.of("packed_ice"));
				}
			}
			// The ore: silver in lumps all round, and one of tusk in the deepest corner.
			for (int lump = 0; lump < 8; lump++) {
				boolean left = r.nextBoolean();
				int dx = lump < 5 ? r.nextInt(13) - 6 : left ? -9 : 9, z = lump < 5 ? (int) Math.round(middle - 13 * Math.sqrt(1 - dx * dx / 100.0)) - 1 : middle - 4 - r.nextInt(5), y = f + r.nextInt(5);
				lump(r, nose.x() + dx, y, z, lump == 0 ? p.ores()[3] : p.ores()[2], lump == 0 ? 5 : 4 + r.nextInt(4));
			}
			set(nose.x() - 6, f, back + 5, Blk.of("barrel[facing=up]"));
			nooks.add(new Nook(new BlockPos(nose.x() - 6, f, back + 5), "crossing_hollow", List.of()));
			// The way down for whoever has let the last castle go by.
			int mx = nose.x() + 9, front = (int) Math.floor(nose.lip(mx) - 0.3), mz = front - 1, road = over(CrossingRoad.high(CrossingRoad.across(nose.ramp(), mx + 0.5)));
			while (mz > front - 6 && !CrossingLane.free(mx - 2, road, mz, mx, f - 1, mz + 1)) {
				mz--;
			}
			fill(mx - 2, road, mz, mx - 1, f - 1, mz + 1, air);
			for (int y = road - 1; y <= f + 2; y++) {
				set(mx, y, mz, log);
				if (y > road + 3 && y < f) {
					set(mx - 1, y, mz, Blk.of("ladder[facing=west]"));
				}
			}
			for (int y = f; y <= f + 3; y++) {
				set(mx - 1, y, mz, y < f + 2 ? Blk.of("ladder[facing=west]") : air);
			}
			set(mx, f + 3, mz, lamp);
			lamps.add(new BlockPos(mx, f + 3, mz));
		}
	}

	private void lump(Random r, int x, int y, int z, BlockState ore, int size) {
		for (int i = 0; i < size; i++) {
			long at = BlockPos.asLong(x, y, z);
			BlockState there = drawn.get(at);
			if (there == null || !there.isAir()) {
				drawn.put(at, ore);
			}
			switch (r.nextInt(3)) {
				case 0 -> x += r.nextInt(3) - 1;
				case 1 -> y += r.nextInt(3) - 1;
				default -> z += r.nextInt(3) - 1;
			}
		}
	}

	// the hole at the last turn

	/** A drift of old snow on the outer edge of the last turn with a gap in it as a feather would leave one. What is in the gap is sea, and above it sky. */
	private void feather() {
		int x = CrossingLand.FEATHER_X, z = CrossingLand.FEATHER_Z, y = CrossingLand.FEATHER;
		BlockState sea = Blk.of("cyan_terracotta"), foam = Blk.of("light_gray_concrete"), sky = Blk.of("light_gray_concrete_powder");
		for (int dz = -11; dz <= 11; dz++) {
			double high = 18.6 * Math.pow(Math.cos(dz / 11.8 * Math.PI / 2), 0.75) + 1.2 * at(CrossingWall.ROCK + 140, dz * 1.0, 3, 5);
			for (int back = 0; back < 5; back++) {
				int top = (int) Math.round(high - back * back * 0.8);
				for (int up = -3; up <= top; up++) {
					set(x - back, y + up, z + dz, up > top - 2 || at(CrossingWall.ROCK + 141, dz + back * 5, up, 5) > 0.2 ? snow : p.firn());
				}
				if (top > 0) {
					set(x - back, y + top + 1, z + dz, Blk.of("snow[layers=" + (1 + Math.floorMod(dz * 3 + back, 5)) + "]"));
				}
			}
			// It runs out over the road in front.
			int foot = (int) Math.round(3.8 - Math.abs(Math.abs(dz) - 6) * 0.8);
			for (int up = 0; up < foot && Math.abs(dz) > 3; up++) {
				set(x + 1, y + up, z + dz, snow);
			}
		}
		// Narrower than what is painted over it, so that nobody sees the steps.
		for (int up = 0; up <= 16; up++) {
			int wide = up < 4 || up > 15 ? 0 : 1;
			for (int dz = -wide; dz <= 0; dz++) {
				set(x, y + up, z + dz, air);
				set(x - 1, y + up, z + dz, up > 8 ? sky : up % 3 == 1 ? foam : sea);
			}
		}
	}

	// what a sign hangs on

	/** Where the arm of the empty bracket ends, for the creak of it. */
	public static final BlockPos ARM = new BlockPos((int) CrossingRoad.round(4).x + 91, CrossingRoad.BENDS[4] + 46, (int) CrossingRoad.round(4).z + 6);

	/** A post as high as a mast on the outer edge of the highest turning place, with an arm that reaches out over the drop and two chains on it. The sign is not there. It walks up and down in front of it. */
	private void bracket() {
		Vec3 middle = CrossingRoad.round(4);
		// Past the edge, where no head swings.
		int x = (int) middle.x + 63, y = CrossingRoad.BENDS[4], z = (int) middle.z + 6, high = 50, reach = 30;
		BlockState oak = Blk.of("dark_oak_log"), beam = Blk.of("dark_oak_log[axis=x]"), iron = Blk.of("polished_blackstone"), chain = Blk.of("iron_chain[axis=y]");
		fill(x - 2, y - 14, z - 2, x + 3, y + 2, z + 3, p.stone());
		fill(x - 1, y + 3, z - 1, x + 2, y + 4, z + 2, p.slate());
		for (int up = 5; up <= high; up++) {
			fill(x, y + up, z, x + 1, y + up, z + 1, oak);
			if (up % 9 == 5) {
				fill(x - 1, y + up, z - 1, x + 2, y + up, z + 2, iron);
				fill(x, y + up, z, x + 1, y + up, z + 1, oak);
			}
		}
		fill(x - 5, y + high - 4, z, x + reach, y + high - 3, z + 1, beam);
		for (int i = 0; i < 17; i++) {
			// The stay below the arm, and above it a bar of iron that bends down to its end.
			fill(x + 2 + i, y + high - 21 + i, z, x + 3 + i, y + high - 21 + i, z + 1, beam);
		}
		for (int i = 0; i <= reach - 2; i++) {
			double t = i / (reach - 2.0);
			set(x + 2 + i, y + high - 2 + (int) Math.round(3.4 * (1 - t) * (1 - t)), z, iron);
		}
		fill(x, y + high + 1, z, x + 1, y + high + 3, z + 1, oak);
		set(x, y + high + 4, z, Blk.of("lantern"));
		for (int at : new int[] {14, 28}) {
			set(x + at, y + high - 5, z, iron);
			fill(x + at, y + high - (at == 14 ? 13 : 18), z, x + at, y + high - 6, z, chain);
		}
		for (int i = 0; i < 12; i++) {
			// The end of one of them still has its ring.
			double a = i / 12.0 * Math.PI * 2;
			set(x + 28 + (int) Math.round(Math.cos(a) * 1.6), y + high - 20 + (int) Math.round(Math.sin(a) * 1.6), z, iron);
		}
		for (int up = 0; up <= high - 5; up++) {
			set(x - 1, y + up + (up < 3 ? 3 : 0), z, up < 5 ? p.slate() : Blk.of("ladder[facing=west]"));
		}
	}

	// a stone for every thousand

	private void stones() {
		for (int i = 1; i <= 5; i++) {
			var at = CrossingRoad.at(i * 1000);
			int ramp = CrossingRoad.ramp(i * 1000), x = (int) Math.floor(at.x), y = over(at.y);
			if (ramp < 0) {
				continue;
			}
			int z = (int) Math.floor(CrossingWall.inner(ramp, x + 0.5)) + 1;
			fill(x - 1, y - 1, z, x + 1, y + 1, z, p.slate());
			set(x, y + 2, z, p.slate());
			set(x - 1, y + 2, z, Blk.of("snow[layers=3]"));
			set(x + 1, y + 2, z, Blk.of("snow[layers=4]"));
			set(x, y + 3, z, Blk.of("snow[layers=2]"));
			set(x, y + 1, z + 1, Blk.of("spruce_wall_sign[facing=south]"));
			nooks.add(new Nook(new BlockPos(x, y + 1, z + 1), "sign", List.of("To the inn", (6 - i) + ",000", "", i == 5 ? "There is room." : i == 3 ? "Half way." : i == 1 ? "Room for 37." : "")));
		}
	}
}
