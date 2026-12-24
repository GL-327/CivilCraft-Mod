package com.civilcraft.world.copies;

import com.civilcraft.world.structure.StructureSpec;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.BitSet;
import java.util.Deque;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.ScaffoldingBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.TrapDoorBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.block.state.properties.Half;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Walks through the places of a copy where they really stand, with the land round them as it is: comes from outside, opens doors, climbs steps and ladders and
 * swims. Every chest and every note has to be somewhere somebody can get to, and no room may be shut. The environment variable {@code CC_WAYS} picks the copies by label, with
 * commas, or all of them with {@code all}.
 */
public class WaysTest {
	private static final List<String> USUAL = List.of("A6", "B3", "C7");
	private static final int FAR = 2600, ROUND = 7, LEAST = 60;
	private static final byte FREE = 0, FULL = 1, HALF = 2, STEP = 3, FENCE = 4, CLIMB = 5, SWIM = 6, FLAP = 7;
	/** Places with a way in that no walk finds: a door that leads elsewhere, a jump that a creature or a machine gives. */
	private static final Set<String> KNOWN = Set.of();

	private static int plans;

	private record Look(Copy copy, CopySites.Placed placed) {
	}

	@GameTest(maxTicks = 200_000)
	public void everyChestInACopyCanBeReached(GameTestHelper helper) {
		String chosen = System.getenv("CC_WAYS");
		boolean usual = chosen == null || chosen.isBlank();
		List<Copy> copies = usual ? USUAL.stream().map(Copies::byLabel).toList()
			: chosen.equals("all") ? List.copyOf(Copies.all()) : java.util.Arrays.stream(chosen.split(",")).map(Copies::byLabel).toList();
		Deque<Look> left = new ArrayDeque<>();
		for (Copy copy : copies) {
			CopySites sites = CopyWorlds.sites(copy);
			BlockPos in = sites.arrival();
			Map<String, CopySites.Placed> first = new LinkedHashMap<>();
			sites.near(in.getX(), in.getZ(), FAR).stream().sorted(java.util.Comparator.comparingDouble(each -> Math.hypot(each.middleX() - in.getX(), each.middleZ() - in.getZ())))
				.forEach(each -> first.putIfAbsent(each.spec().id(), each));
			first.values().forEach(each -> left.add(new Look(copy, each)));
		}
		List<String> wrong = new ArrayList<>();
		int[] count = {0};
		helper.onEachTick(() -> {
			Look look = left.poll();
			if (look == null) {
				System.out.println("[ways] " + count[0] + " places walked, " + wrong.size() + " things wrong");
				helper.assertTrue(wrong.isEmpty(), wrong.size() + " things nobody can get to, such as " + (wrong.isEmpty() ? "" : wrong.getFirst()));
				helper.succeed();
				return;
			}
			count[0]++;
			for (String each : walk(look.copy(), look.placed())) {
				System.out.println("[ways] " + look.copy().label + " " + look.placed().spec().id() + ": " + each);
				if (!KNOWN.contains(look.placed().spec().id()) && !each.startsWith("a shut room")) {
					wrong.add(look.copy().label + " " + look.placed().spec().id() + ": " + each);
				}
			}
		});
	}

	private static List<String> walk(Copy copy, CopySites.Placed placed) {
		ServerLevel level = CopyWorlds.level(copy);
		StructureSpec spec = placed.spec();
		int x0 = placed.x() - ROUND, z0 = placed.z() - ROUND, nx = placed.width() + 2 * ROUND, nz = placed.depth() + 2 * ROUND;
		for (int cx = x0 - 16 >> 4; cx <= x0 + nx + 16 >> 4; cx++) {
			for (int cz = z0 - 16 >> 4; cz <= z0 + nz + 16 >> 4; cz++) {
				level.getChunk(cx, cz);
			}
		}
		int y0 = Math.max(level.getMinY(), placed.y() - 26), y1 = Math.min(level.getMaxY(), placed.y() + spec.sizeY() + 8), ny = y1 - y0 + 1;
		Walk walk = new Walk(nx, ny, nz);
		BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
		for (int y = 0; y < ny; y++) {
			for (int z = 0; z < nz; z++) {
				for (int x = 0; x < nx; x++) {
					at.set(x0 + x, y0 + y, z0 + z);
					walk.grid[walk.index(x, y, z)] = kind(level, level.getBlockState(at), at);
				}
			}
		}
		Deque<Integer> starts = new ArrayDeque<>();
		for (int x = 1; x < nx - 1; x++) {
			for (int z = 1; z < nz - 1; z++) {
				if (x >= ROUND - 1 && z >= ROUND - 1 && x <= nx - ROUND && z <= nz - ROUND) {
					continue;
				}
				// The ground a place stands on, and not the clouds or the bed over it.
				int ground = placed.y() + placed.sink() - y0;
				for (int y = Math.min(ground + 7, ny - 3); y >= Math.max(1, ground - 24); y--) {
					int i = walk.index(x, y, z);
					if (walk.stands(i)) {
						starts.add(i);
						break;
					}
				}
			}
		}
		List<String> out = new ArrayList<>();
		boolean ground = !starts.isEmpty();
		if (!ground || copy.floats()) {
			// It hangs in the air. Whoever gets there lands on it from above.
			for (int x = ROUND; x < nx - ROUND; x += 3) {
				for (int z = ROUND; z < nz - ROUND; z += 3) {
					for (int y = ny - 4; y > 1; y--) {
						int i = walk.index(x, y, z);
						if (walk.stands(i)) {
							starts.add(i);
							break;
						}
						if (walk.grid[i] == FULL) {
							break;
						}
					}
				}
			}
			// Or steps in at its rim, off a bridge or a rope.
			for (int x = ROUND; x < nx - ROUND; x++) {
				for (int z = ROUND; z < nz - ROUND; z++) {
					for (Direction way : Direction.Plane.HORIZONTAL) {
						int ox = x + way.getStepX(), oz = z + way.getStepZ();
						if (!stands(placed, x - ROUND, z - ROUND) || stands(placed, ox - ROUND, oz - ROUND)) {
							continue;
						}
						for (int y = 1; y < ny - 3; y++) {
							if (walk.stands(walk.index(x, y, z)) && walk.grid[walk.index(ox, y, oz)] == FREE && walk.grid[walk.index(ox, y + 1, oz)] == FREE) {
								starts.add(walk.index(x, y, z));
							}
						}
					}
				}
			}
		}
		if (!ground) {
			out.add("a shut room is not looked for: nothing but air round it, " + starts.size() + " spots to land on");
		}
		String other = differs(level, placed);
		if (other != null) {
			out.add("a shut room or not, this is not as it was drawn: " + other);
		}
		BitSet reached = walk.reach(starts);
		for (StructureSpec.LootMarker marker : spec.loot()) {
			BlockPos pos = placed.at(marker.x(), marker.y(), marker.z());
			if (!walk.near(reached, pos.getX() - x0, pos.getY() - y0, pos.getZ() - z0)) {
				out.add("no way to the " + marker.kind() + " at " + marker.x() + " " + marker.y() + " " + marker.z() + " (" + pos.toShortString() + ")");
			}
		}
		for (StructureSpec.NoteMarker note : spec.notes()) {
			BlockPos pos = placed.at(note.x(), note.y(), note.z());
			if (!walk.near(reached, pos.getX() - x0, pos.getY() - y0, pos.getZ() - z0)) {
				out.add("no way to the note at " + note.x() + " " + note.y() + " " + note.z() + " (" + pos.toShortString() + ")");
			}
		}
		if (plans < 4 && out.stream().anyMatch(each -> each.startsWith("no way"))) {
			plans++;
			walk.draw(reached, placed.y() + placed.sink() - y0 + 1);
		}
		if (out.isEmpty() || !out.getFirst().startsWith("a shut room is not")) {
			for (int[] box : walk.shut(reached, Math.max(1, placed.y() - y0 + 1))) {
				BlockPos low = new BlockPos(box[1] + x0, box[2] + y0, box[3] + z0), high = new BlockPos(box[4] + x0, box[5] + y0, box[6] + z0);
				int[] a = com.civilcraft.world.structure.Placer.unturn(spec, placed.rotation(), low.getX() - placed.x(), low.getZ() - placed.z());
				int[] b = com.civilcraft.world.structure.Placer.unturn(spec, placed.rotation(), high.getX() - placed.x(), high.getZ() - placed.z());
				out.add("a shut room of " + box[0] + ", x " + Math.min(a[0], b[0]) + ".." + Math.max(a[0], b[0]) + " y " + (low.getY() - placed.y()) + ".." + (high.getY() - placed.y())
					+ " z " + Math.min(a[1], b[1]) + ".." + Math.max(a[1], b[1]));
			}
		}
		return out;
	}

	/** Whether a column of a place's square, turned as it stands, has anything of the place in it. */
	private static boolean stands(CopySites.Placed placed, int dx, int dz) {
		if (dx < 0 || dz < 0 || dx >= placed.width() || dz >= placed.depth()) {
			return false;
		}
		int[] cell = com.civilcraft.world.structure.Placer.unturn(placed.spec(), placed.rotation(), dx, dz);
		return placed.spec().lowest(cell[0], cell[1]) >= 0;
	}

	/** What of a place is something else in the world than on its drawing: which blocks went and what is there now, the most common first. */
	private static String differs(ServerLevel level, CopySites.Placed placed) {
		StructureSpec spec = placed.spec();
		net.minecraft.world.level.block.Rotation turn = com.civilcraft.world.structure.Placer.rotation(placed.rotation());
		Map<String, Integer> gone = new LinkedHashMap<>();
		Map<String, String> first = new LinkedHashMap<>();
		Set<BlockPos> marked = new java.util.HashSet<>();
		spec.loot().forEach(each -> marked.add(new BlockPos(each.x(), each.y(), each.z())));
		spec.notes().forEach(each -> marked.add(new BlockPos(each.x(), each.y(), each.z())));
		for (int sx = 0; sx < spec.sizeX(); sx++) {
			for (int sz = 0; sz < spec.sizeZ(); sz++) {
				int lowest = spec.lowest(sx, sz);
				for (int sy = Math.max(0, lowest); lowest >= 0 && sy < spec.sizeY(); sy++) {
					BlockPos pos = placed.at(sx, sy, sz);
					BlockState drawn = spec.state(sx, sy, sz).rotate(turn), now = level.getBlockState(pos);
					if (drawn.getBlock() == now.getBlock() || marked.contains(new BlockPos(sx, sy, sz))) {
						continue;
					}
					String kind = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(drawn.getBlock()).getPath() + " is now " + net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(now.getBlock()).getPath();
					gone.merge(kind, 1, Integer::sum);
					first.putIfAbsent(kind, sx + " " + sy + " " + sz);
				}
			}
		}
		return gone.isEmpty() ? null : gone.entrySet().stream().sorted((a, b) -> b.getValue() - a.getValue()).limit(6)
			.map(each -> each.getValue() + " " + each.getKey() + " (" + first.get(each.getKey()) + ")").collect(java.util.stream.Collectors.joining(", "));
	}

	private static byte kind(ServerLevel level, BlockState state, BlockPos pos) {
		if (state.isAir()) {
			return FREE;
		}
		if (state.is(BlockTags.CLIMBABLE) || state.getBlock() instanceof ScaffoldingBlock) {
			return CLIMB;
		}
		if (state.getFluidState().is(FluidTags.LAVA)) {
			return FENCE;
		}
		if (state.getBlock() instanceof DoorBlock door) {
			return door.type() == BlockSetType.IRON ? FULL : FREE;
		}
		if (state.getBlock() instanceof FenceGateBlock) {
			return FREE;
		}
		if (state.getBlock() instanceof TrapDoorBlock) {
			return state.getValue(TrapDoorBlock.OPEN) ? FREE : FLAP;
		}
		if (state.getBlock() instanceof StairBlock) {
			return state.getValue(StairBlock.HALF) == Half.BOTTOM ? STEP : FULL;
		}
		VoxelShape shape = state.getCollisionShape(level, pos);
		if (shape.isEmpty()) {
			return state.getFluidState().is(FluidTags.WATER) ? SWIM : FREE;
		}
		AABB box = shape.bounds();
		boolean wide = box.getXsize() > 0.8 && box.getZsize() > 0.8;
		if (wide && box.maxY < 0.13) {
			return FREE;
		}
		if (wide && box.maxY <= 0.6) {
			return HALF;
		}
		return wide && box.maxY <= 1.0 ? FULL : FENCE;
	}

	/** A box of blocks that somebody can be led through. */
	private static final class Walk {
		final byte[] grid;
		final int nx, ny, nz, up;
		final int[] sides;

		Walk(int nx, int ny, int nz) {
			this.nx = nx;
			this.ny = ny;
			this.nz = nz;
			up = nx * nz;
			grid = new byte[up * ny];
			sides = new int[] {1, -1, nx, -nx};
		}

		int index(int x, int y, int z) {
			return (y * nz + z) * nx + x;
		}

		byte at(int i) {
			return i < 0 || i >= grid.length ? FULL : grid[i];
		}

		private static boolean open(byte kind) {
			return kind == FREE || kind == CLIMB || kind == SWIM || kind == FLAP;
		}

		/** Whether somebody can be here: feet in this cell, on a floor, on a low step, on a ladder or in the water. */
		boolean stands(int i) {
			byte k = at(i);
			if (k == HALF || k == STEP) {
				return open(at(i + up)) && (open(at(i + 2 * up)) || at(i + 2 * up) == FENCE);
			}
			if (!open(k) || !open(at(i + up))) {
				return false;
			}
			return k == CLIMB || k == SWIM || k == FLAP || at(i - up) != FREE;
		}

		private boolean inside(int from, int to, int side) {
			int a = from % nx, b = to % nx;
			return to >= 0 && to < grid.length && Math.abs(a - b) <= 1 && from / up == to / up;
		}

		BitSet reach(Deque<Integer> starts) {
			BitSet seen = new BitSet(grid.length);
			Deque<Integer> todo = new ArrayDeque<>();
			for (int i : starts) {
				if (!seen.get(i)) {
					seen.set(i);
					todo.add(i);
				}
			}
			while (!todo.isEmpty()) {
				int i = todo.poll();
				byte k = at(i), below = at(i - up);
				if (k == CLIMB || k == SWIM || k == FLAP || below == CLIMB || below == SWIM || below == FLAP) {
					for (int j : new int[] {i + up, i - up}) {
						if (stands(j) || at(j) == CLIMB || at(j) == SWIM) {
							go(j, seen, todo);
						}
					}
				}
				boolean low = k == HALF || k == STEP, high = open(at(i + 2 * up)) && (!low || open(at(i + 3 * up)) || at(i + 3 * up) == FENCE);
				for (int side : sides) {
					int j = i + side;
					if (!inside(i, j, side)) {
						continue;
					}
					// A fence is too high to get up on.
					if (at(j) != FENCE && stands(j + up) && (high || low && open(at(i + 2 * up)))) {
						go(j + up, seen, todo);
					}
					if (stands(j)) {
						go(j, seen, todo);
					} else if (open(at(j)) && open(at(j + up))) {
						for (int n = 0, d = j - up; n < 4 && d >= 0; n++, d -= up) {
							if (stands(d)) {
								go(d, seen, todo);
								break;
							}
							if (!open(at(d))) {
								break;
							}
						}
					}
				}
			}
			return seen;
		}

		private void go(int j, BitSet seen, Deque<Integer> todo) {
			if (j >= 0 && j < grid.length && !seen.get(j)) {
				seen.set(j);
				todo.add(j);
			}
		}

		/** The plan of two courses, to see why nobody gets in: a star is where somebody was. */
		void draw(BitSet reached, int from) {
			for (int y = from; y < from + 2; y++) {
				System.out.println("[ways] plan at " + (y - from + 1) + " over the ground");
				for (int z = 0; z < nz; z++) {
					StringBuilder row = new StringBuilder();
					for (int x = 0; x < nx; x++) {
						int i = index(x, y, z);
						row.append(reached.get(i) ? '*' : ".#_/|HwT".charAt(at(i)));
					}
					System.out.println("[ways] plan " + row);
				}
			}
		}

		/** Whether somebody who was led about could open something here. */
		boolean near(BitSet reached, int x, int y, int z) {
			for (int dy = -2; dy <= 2; dy++) {
				for (int dx = -2; dx <= 2; dx++) {
					for (int dz = -2; dz <= 2; dz++) {
						int a = x + dx, b = y + dy, c = z + dz;
						if (a >= 0 && b >= 0 && c >= 0 && a < nx && b < ny && c < nz && reached.get(index(a, b, c))) {
							return true;
						}
					}
				}
			}
			return false;
		}

		/** Floors with a roof over them that nobody can walk to, room by room: how large, and the box each lies in. */
		List<int[]> shut(BitSet reached, int from) {
			BitSet lost = new BitSet(grid.length);
			for (int y = from; y < ny - 2; y++) {
				for (int z = ROUND; z < nz - ROUND; z++) {
					for (int x = ROUND; x < nx - ROUND; x++) {
						int i = index(x, y, z);
						if (grid[i] == FREE && !reached.get(i) && stands(i) && roofed(i)) {
							lost.set(i);
						}
					}
				}
			}
			List<int[]> rooms = new ArrayList<>();
			for (int first = lost.nextSetBit(0); first >= 0; first = lost.nextSetBit(first + 1)) {
				Deque<Integer> todo = new ArrayDeque<>(List.of(first));
				lost.clear(first);
				int[] box = {0, nx, ny, nz, 0, 0, 0};
				while (!todo.isEmpty()) {
					int i = todo.poll(), x = i % nx, y = i / up, z = i / nx % nz;
					box[0]++;
					box[1] = Math.min(box[1], x);
					box[2] = Math.min(box[2], y);
					box[3] = Math.min(box[3], z);
					box[4] = Math.max(box[4], x);
					box[5] = Math.max(box[5], y);
					box[6] = Math.max(box[6], z);
					for (int side : sides) {
						for (int j : new int[] {i + side, i + side + up, i + side - up}) {
							if (j >= 0 && lost.get(j)) {
								lost.clear(j);
								todo.add(j);
							}
						}
					}
				}
				if (box[0] >= LEAST && box[4] - box[1] > 2 && box[6] - box[3] > 2) {
					rooms.add(box);
				}
			}
			return rooms;
		}

		private boolean roofed(int i) {
			for (int n = 2; n < 12; n++) {
				if (at(i + n * up) == FULL && i + n * up < grid.length) {
					return true;
				}
			}
			return false;
		}
	}
}
