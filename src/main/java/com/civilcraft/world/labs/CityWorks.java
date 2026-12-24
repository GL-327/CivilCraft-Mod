package com.civilcraft.world.labs;

import com.civilcraft.CivilCraft;
import com.civilcraft.world.copies.land.Noise;
import com.civilcraft.world.structure.Footing;
import com.civilcraft.world.structure.Joins;
import com.civilcraft.world.structure.Placer;
import com.civilcraft.world.structure.StructureSpec;
import java.util.ArrayList;
import java.util.BitSet;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.stream.Stream;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoublePlantBlock;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;

/**
 * Puts one lab city up, a little in every tick. First the land is measured and each terrace gets the level that moves the least of it. Then
 * the ground is raised and cut column by column, with its trees and all where nothing is built, the avenue is laid and the fence goes round,
 * the pieces go down one after the other and grass and snow come back. The city's record says how far it got, so one cut short by a stop is
 * finished the next time somebody comes near.
 */
final class CityWorks {
	private enum Phase {
		MEASURE, SHAPE, STREETS, PIECES, GREEN, DONE
	}

	/** A kind of paving: whole and as the slab that makes half a step of it. */
	private record Paving(BlockState full, BlockState slab) {
		static Paving of(String full, String slab) {
			return new Paving(block(full), block(slab));
		}
	}

	/** Block changes in one tick and columns looked at in one. */
	private static final int WRITES = 4000;
	private static final int LOOKS = 5000;
	/** The ground is cleared this far to either side of the avenue: the lots and a little more. Trees further out stay. */
	private static final int CLEAR = 58;
	/** The road goes on this far outside the gate before the land has it back. */
	private static final int APPROACH = 24;
	/** The square leaves this many rows of its two ends to the avenue. */
	private static final int SQUARE_ENDS = 6;
	/** Layers of the ground that move with the plants and trees on it. */
	private static final int SOIL = 3;
	private static final int BAY = 6;

	private static final BlockState AIR = Blocks.AIR.defaultBlockState();
	private static final BlockState DIRT = Blocks.DIRT.defaultBlockState();
	private static final BlockState STONE = Blocks.STONE.defaultBlockState();
	private static final Paving ROAD = Paving.of("gray_concrete", "gray_concrete_slab");
	private static final Paving LINE = Paving.of("yellow_concrete", "yellow_concrete_slab");
	private static final Paving CROSSING = Paving.of("white_concrete", "white_concrete_slab");
	private static final Paving KERB = Paving.of("smooth_stone", "smooth_stone_slab");
	private static final Paving[] CRACKED = {Paving.of("deepslate_tiles", "deepslate_tile_slab"), Paving.of("cracked_deepslate_tiles", "deepslate_tile_slab"),
		Paving.of("cobbled_deepslate", "cobbled_deepslate_slab")};
	private static final Paving[] PAVEMENT = {Paving.of("light_gray_concrete", "light_gray_concrete_slab"), Paving.of("light_gray_concrete", "light_gray_concrete_slab"),
		Paving.of("polished_andesite", "polished_andesite_slab"), Paving.of("andesite", "andesite_slab")};
	private static final BlockState[] BROKEN = {block("coarse_dirt"), block("gravel"), block("grass_block"), block("grass_block"), block("moss_block")};
	private static final BlockState[] TRACK = {block("gravel"), block("gravel"), block("coarse_dirt"), block("andesite")};
	private static final BlockState POST = block("polished_tuff_wall");
	private static final BlockState POST_FOOT = block("polished_tuff");
	private static final BlockState PLINTH = block("light_gray_concrete");
	private static final BlockState PLINTH_WORN = block("andesite");
	private static final BlockState RUBBLE = block("light_gray_concrete_slab");
	private static final BlockState MESH = block("waxed_weathered_copper_bars");
	private static final String[] FLOWERS = {"dandelion", "oxeye_daisy", "azure_bluet", "cornflower", "poppy"};

	private final ServerLevel level;
	private final LabCities.City city;
	private final CityPlan.City plan;
	private final Runnable save;
	private final int firstAcross = -CityPlan.HALF - CityLand.BLEND;
	private final int firstAlong;
	private final int wide = 2 * (CityPlan.HALF + CityLand.BLEND) + 1;
	private final int deep;
	private final int[] ground;
	private final BitSet wet = new BitSet();
	private final CompletableFuture<Void> drawings;
	private final BlockPos.MutableBlockPos spot = new BlockPos.MutableBlockPos();
	/** What the ground last looked like where it was dry: a shore put over water takes it on. */
	private BlockState shore = Blocks.GRASS_BLOCK.defaultBlockState();
	private Phase phase;
	private int next;
	private int written;
	private boolean busy;

	CityWorks(ServerLevel level, LabCities.City city, CityPlan.City plan, Runnable save) {
		this.level = level;
		this.city = city;
		this.plan = plan;
		this.save = save;
		firstAlong = plan.from() - CityLand.BLEND;
		deep = plan.to() + CityLand.BLEND - firstAlong + 1;
		ground = new int[wide * deep];
		phase = city.stage < 2 ? Phase.MEASURE : city.stage == 2 ? Phase.PIECES : Phase.GREEN;
		// Reading the largest of them takes a while, so another thread does it while the ground is made ready.
		drawings = CompletableFuture.runAsync(() -> Stream.concat(plan.pieces().stream(), plan.street().stream()).forEach(piece -> StructureSpec.load(piece.spec())), LabCities::aside);
	}

	private static BlockState block(String name) {
		return BuiltInRegistries.BLOCK.getValue(Identifier.withDefaultNamespace(name)).defaultBlockState();
	}

	/** One tick's worth. True once the city stands. */
	boolean step() {
		written = 0;
		for (int looks = 0; looks < LOOKS && written < WRITES && phase != Phase.DONE; looks++) {
			if (phase == Phase.PIECES) {
				if (!pieces()) {
					return false;
				}
				continue;
			}
			if (next == ground.length) {
				if (!over()) {
					return false;
				}
				next = 0;
				continue;
			}
			int across = firstAcross + next / deep;
			int along = firstAlong + next % deep;
			switch (phase) {
				case MEASURE -> measure(across, along);
				case SHAPE -> shape(across, along);
				case STREETS -> pave(across, along);
				default -> green(across, along);
			}
			next++;
		}
		return phase == Phase.DONE;
	}

	/** A phase that goes over the ground column by column is through. False while something is still being waited for. */
	private boolean over() {
		switch (phase) {
			case MEASURE -> {
				if (city.levels == null) {
					city.levels = levels();
				}
				city.stage = 1;
				phase = Phase.SHAPE;
			}
			case SHAPE -> phase = Phase.STREETS;
			case STREETS -> {
				if (!drawings.isDone()) {
					return false;
				}
				fence();
				furnish();
				clear();
				city.stage = 2;
				phase = Phase.PIECES;
			}
			default -> {
				clear();
				phase = Phase.DONE;
			}
		}
		save.run();
		return true;
	}

	private int x(int across, int along) {
		return city.x + CityPlan.turned(city.turn, across, along)[0];
	}

	private int z(int across, int along) {
		return city.z + CityPlan.turned(city.turn, across, along)[1];
	}

	private void put(int x, int y, int z, BlockState state) {
		if (level.getBlockState(spot.set(x, y, z)) != state) {
			level.setBlock(spot, state, Joins.FLAGS);
			written++;
		}
	}

	private double chance(int across, int along, int salt) {
		return Noise.unit(Noise.hash(city.seed, across, along, salt));
	}

	// the ground

	/** Notes how high the ground is, below any tree, or how high the water stands over it. */
	private void measure(int across, int along) {
		int x = x(across, along);
		int z = z(across, along);
		int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1;
		for (int steps = 0; steps < 64 && y > level.getMinY(); steps++, y--) {
			BlockState state = level.getBlockState(spot.set(x, y, z));
			if (!state.getFluidState().isEmpty()) {
				wet.set(next);
				break;
			}
			if (state.isSolid() && !state.is(BlockTags.LOGS) && !state.is(BlockTags.LEAVES) && !state.is(Blocks.MUSHROOM_STEM) && !state.is(Blocks.RED_MUSHROOM_BLOCK)
				&& !state.is(Blocks.BROWN_MUSHROOM_BLOCK)) {
				break;
			}
		}
		ground[next] = y;
	}

	private int[] levels() {
		List<int[]> heights = new ArrayList<>();
		int[] least = new int[plan.terraces().size()];
		for (int i = 0; i < least.length; i++) {
			CityPlan.Terrace terrace = plan.terraces().get(i);
			int rows = terrace.to() - terrace.from() + 1;
			int[] under = new int[(2 * CityPlan.HALF + 1) * rows];
			least[i] = level.getMinY();
			for (int k = 0; k < under.length; k++) {
				int at = (k / rows + CityLand.BLEND) * deep + terrace.from() + k % rows - firstAlong;
				under[k] = ground[at];
				least[i] = wet.get(at) ? Math.max(least[i], ground[at] + 1) : least[i];
			}
			heights.add(under);
		}
		return CityLand.levels(heights, least);
	}

	private void shape(int across, int along) {
		double out = CityLand.out(plan, across, along);
		if (out >= CityLand.BLEND) {
			return;
		}
		int was = ground[next];
		int want = CityLand.target(plan, city.levels, across, along, was);
		int x = x(across, along);
		int z = z(across, along);
		if (wet.get(next)) {
			if (out == 0 || want > was) {
				drain(x, z, want);
			}
		} else if (out == 0 && bare(across, along)) {
			flatten(x, z, was, want);
		} else if (want != was) {
			shift(x, z, was, want - was);
		}
	}

	/** Whether nothing may be left growing here because something is built on it. */
	private boolean bare(int across, int along) {
		int side = Math.abs(across);
		int ragged = (int) (4 * chance(Math.floorDiv(along, 3), across > 0 ? 1 : 2, 3));
		if (side <= CLEAR + ragged || Math.abs(side - CityPlan.FENCE) <= 1 || Math.abs(along - plan.fenceFrom()) <= 1 || Math.abs(along - plan.fenceTo()) <= 1) {
			return true;
		}
		for (CityPlan.Placed piece : plan.pieces()) {
			if (piece.spec().equals(CityPlan.TOWER.spec()) && piece.covers(across, along, 2)) {
				return true;
			}
		}
		return false;
	}

	/** Takes a column down or builds it up to a level and leaves it bare, with the block the land shows on top. */
	private void flatten(int x, int z, int was, int want) {
		BlockState top = Placer.land(level, x, was, z);
		shore = top.hasProperty(BlockStateProperties.SNOWY) ? top.setValue(BlockStateProperties.SNOWY, false) : top;
		for (int y = level.getHeight(Heightmap.Types.WORLD_SURFACE, x, z) - 1; y > want; y--) {
			put(x, y, z, AIR);
		}
		fill(x, z, Math.min(was, want - 2), was, want);
	}

	/** Fills a column from {@code from} up to a level. Below {@code was} only what is hollow is filled. */
	private void fill(int x, int z, int from, int was, int want) {
		for (int y = from; y < want; y++) {
			if (y >= was || !level.getBlockState(spot.set(x, y, z)).isSolid()) {
				put(x, y, z, want - y > SOIL + 1 ? STONE : DIRT);
			}
		}
		put(x, want, z, shore);
	}

	/** Fills water in up to a level. */
	private void drain(int x, int z, int want) {
		int floor = level.getHeight(Heightmap.Types.OCEAN_FLOOR, x, z);
		for (int y = level.getHeight(Heightmap.Types.WORLD_SURFACE, x, z) - 1; y > want; y--) {
			put(x, y, z, AIR);
		}
		fill(x, z, Math.min(floor, want), floor, want);
	}

	/** Moves the top of a column up or down with everything that grows on it. */
	private void shift(int x, int z, int was, int move) {
		int high = level.getHeight(Heightmap.Types.WORLD_SURFACE, x, z) - 1;
		int low = was - SOIL;
		if (move > 0) {
			for (int y = high; y >= low; y--) {
				put(x, y + move, z, level.getBlockState(spot.set(x, y, z)));
			}
			BlockState under = level.getBlockState(spot.set(x, low - 1, z));
			for (int y = low; y < low + move; y++) {
				put(x, y, z, under.isSolid() && !under.hasBlockEntity() ? under : STONE);
			}
		} else {
			for (int y = low; y <= high; y++) {
				put(x, y + move, z, level.getBlockState(spot.set(x, y, z)));
			}
			for (int y = high + move + 1; y <= high; y++) {
				put(x, y, z, AIR);
			}
		}
	}

	// the streets

	private void pave(int across, int along) {
		int side = Math.abs(across);
		boolean inside = CityLand.out(plan, across, along) == 0;
		if (along < plan.from()) {
			double gone = (double) (plan.from() - along) / APPROACH;
			if (side <= CityPlan.ROAD && gone <= 1 && !wet.get(next) && chance(across, along, 5) > gone * gone) {
				put(x(across, along), CityLand.target(plan, city.levels, across, along, ground[next]), z(across, along), road(across, along, false).full);
			}
			return;
		}
		if (!inside) {
			return;
		}
		if (side <= CityPlan.AVENUE) {
			if (along >= plan.avenueFrom() && along <= plan.avenueTo() && !square(along)) {
				avenue(across, along);
			}
			return;
		}
		int y = (int) Math.round(CityLand.level(plan, city.levels, along));
		int since = along - plan.terraces().get(CityLand.terrace(plan, along)).to();
		boolean path = CityLand.slope(plan, along) && since >= 3 && since <= 5 && side > CityPlan.AVENUE && side < CityPlan.FENCE - 3;
		boolean track = side >= CityPlan.FENCE - 6 && side <= CityPlan.FENCE - 4 && along > plan.fenceFrom() && along < plan.fenceTo();
		if ((path || track) && Noise.at(city.seed + 11, across, along, 8) > -0.35 && chance(across, along, 6) < 0.8) {
			int x = x(across, along);
			int z = z(across, along);
			put(x, y, z, TRACK[(int) (chance(across, along, 7) * TRACK.length)]);
			if (!level.getBlockState(spot.set(x, y + 1, z)).isSolid()) {
				put(x, y + 1, z, AIR);
			}
		}
		if (!bare(across, along)) {
			loosen(x(across, along), y, z(across, along));
		}
	}

	/** Whether a row belongs to the square, but for its two ends. */
	private boolean square(int along) {
		CityPlan.Placed square = plan.piece(CityPlan.SQUARE);
		return square != null && along >= square.z() + SQUARE_ENDS && along < square.z() + square.depth() - SQUARE_ENDS;
	}

	/** One block of the avenue. Between two terraces it goes up in half steps, so nobody has to jump. */
	private void avenue(int across, int along) {
		int half = (int) Math.round(CityLand.level(plan, city.levels, along) * 2);
		int y = Math.floorDiv(half, 2);
		int x = x(across, along);
		int z = z(across, along);
		int side = Math.abs(across);
		boolean slope = CityLand.slope(plan, along);
		Paving paving = side <= CityPlan.ROAD ? road(across, along, slope) : side == CityPlan.ROAD + 1 ? KERB : PAVEMENT[(int) (chance(across, along, 8) * PAVEMENT.length)];
		double worn = Noise.layers(city.seed + 5, across, along, 9, 2);
		boolean broken = !slope && worn > (side <= CityPlan.ROAD ? 0.42 : 0.3) && chance(across, along, 9) < 0.8;
		put(x, y, z, broken ? gone(Placer.land(level, x, y, z), chance(across, along, 10)) : paving.full);
		put(x, y + 1, z, Math.floorMod(half, 2) == 1 ? paving.slab : AIR);
		for (int up = 2; up <= 4; up++) {
			put(x, y + up, z, AIR);
		}
	}

	/** What shows where the paving is gone: the sand it was laid on, or what grew there since. */
	private static BlockState gone(BlockState land, double roll) {
		if (land.is(Blocks.GRASS_BLOCK)) {
			return BROKEN[(int) (roll * BROKEN.length)];
		}
		return roll < 0.75 ? land.getBlock().defaultBlockState() : roll < 0.9 ? BROKEN[1] : BROKEN[0];
	}

	private Paving road(int across, int along, boolean slope) {
		if (Noise.layers(city.seed + 5, across, along, 9, 2) > 0.22 && chance(across, along, 12) < 0.6) {
			return CRACKED[(int) (chance(across, along, 13) * CRACKED.length)];
		}
		CityPlan.Terrace terrace = plan.terraces().get(CityLand.terrace(plan, along));
		int middle = (terrace.from() + terrace.to()) / 2;
		if (terrace.lots() && !slope && Math.abs(along - middle) <= 1) {
			return Math.floorMod(across, 2) == 0 ? CROSSING : ROAD;
		}
		return across == 0 && Math.floorMod(along, 6) < 3 ? LINE : ROAD;
	}

	/** Leaves whose tree went with the ground find that out and fall by themselves. */
	private void loosen(int x, int floor, int z) {
		for (int y = level.getHeight(Heightmap.Types.WORLD_SURFACE, x, z) - 1; y > floor; y--) {
			BlockState state = level.getBlockState(spot.set(x, y, z));
			if (state.getBlock() instanceof LeavesBlock && !state.getValue(BlockStateProperties.PERSISTENT)) {
				level.scheduleTick(spot.immutable(), state.getBlock(), 1 + Math.floorMod(x + z, 7));
			}
		}
	}

	private void fence() {
		List<BlockPos> joins = new ArrayList<>();
		for (int along = plan.fenceFrom(); along <= plan.fenceTo(); along++) {
			fence(-CityPlan.FENCE, along, along, 1, joins);
			fence(CityPlan.FENCE, along, along, 2, joins);
		}
		for (int across = -CityPlan.FENCE + 1; across < CityPlan.FENCE; across++) {
			if (Math.abs(across) > CityPlan.GATE.sizeX() / 2) {
				fence(across, plan.fenceFrom(), across, 3, joins);
			}
			fence(across, plan.fenceTo(), across, 4, joins);
		}
		Joins.settle(level, joins);
	}

	/** One column of the fence: a post every few blocks, copper bars on a low wall between them and here and there a bay that is torn or gone. */
	private void fence(int across, int along, int run, int side, List<BlockPos> joins) {
		int x = x(across, along);
		int z = z(across, along);
		int y = (int) Math.round(CityLand.level(plan, city.levels, along));
		double fate = chance(Math.floorDiv(run, BAY), side, 14);
		if (Math.floorMod(run, BAY) == 0) {
			put(x, y + 1, z, POST_FOOT);
			int tall = fate < 0.12 ? 2 : 4;
			for (int up = 2; up <= tall; up++) {
				put(x, y + up, z, POST);
				joins.add(new BlockPos(x, y + up, z));
			}
			return;
		}
		if (fate < 0.12) {
			put(x, y + 1, z, chance(across, along, 15) < 0.5 ? RUBBLE : AIR);
			return;
		}
		put(x, y + 1, z, chance(across, along, 15) < 0.25 ? PLINTH_WORN : PLINTH);
		double torn = fate < 0.3 ? 0.45 : 0.03;
		for (int up = 2; up <= 4; up++) {
			if (chance(across + up * 1000, along, 16) >= torn * (up - 1) / 2) {
				put(x, y + up, z, MESH);
				joins.add(new BlockPos(x, y + up, z));
			}
		}
	}

	/** Lamps, benches and what was left in the road. */
	private void furnish() {
		for (CityPlan.Placed thing : plan.street()) {
			StructureSpec spec = StructureSpec.load(thing.spec());
			if (spec != null) {
				CityPlan.Placed at = thing.turned(city.turn);
				Placer.stamp(level, spec, at.rotation(), city.x + at.x(), city.levels[at.terrace()] + 1, city.z + at.z());
			}
		}
	}

	// the pieces

	/** Has the next piece go down. False while one is on its way. */
	private boolean pieces() {
		if (busy || !drawings.isDone()) {
			return false;
		}
		if (city.next >= plan.pieces().size()) {
			city.stage = 3;
			save.run();
			phase = Phase.GREEN;
			next = 0;
			return true;
		}
		CityPlan.Placed piece = plan.pieces().get(city.next).turned(city.turn);
		StructureSpec spec = StructureSpec.load(piece.spec());
		if (spec == null) {
			city.next++;
			return true;
		}
		busy = true;
		Placer.placeLevelled(level, spec, piece.rotation(), city.x + piece.x(), city.levels[piece.terrace()], city.z + piece.z(), site -> {
			if (piece.spec().equals(CityPlan.RING_HALL.spec())) {
				Door door = Doors.place(level, piece.spec(), site.x, site.y, site.z, site.rotation, null);
				city.door = door == null ? null : door.id;
			}
			city.next++;
			busy = false;
			save.run();
		});
		return false;
	}

	// what comes back

	/** Grass and flowers where the ground is open, and snow where it snows. */
	private void green(int across, int along) {
		if (CityLand.out(plan, across, along) > 0) {
			return;
		}
		int x = x(across, along);
		int z = z(across, along);
		BlockPos over = new BlockPos(x, level.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z), z);
		BlockState top = level.getBlockState(over.below());
		if (level.getBiome(over).value().shouldSnow(level, over)) {
			put(x, over.getY(), z, Blocks.SNOW.defaultBlockState());
			if (top.hasProperty(BlockStateProperties.SNOWY)) {
				put(x, over.getY() - 1, z, top.setValue(BlockStateProperties.SNOWY, true));
			}
			return;
		}
		if (!level.getBlockState(over).isAir()) {
			return;
		}
		double roll = chance(across, along, 17);
		double thick = 0.55 + 0.5 * Noise.at(city.seed + 13, across, along, 14);
		if (top.is(Blocks.GRASS_BLOCK)) {
			if (roll < 0.3 * thick) {
				put(x, over.getY(), z, Blocks.SHORT_GRASS.defaultBlockState());
			} else if (roll < 0.36 * thick && level.getBlockState(over.above()).isAir()) {
				BlockState tall = Blocks.TALL_GRASS.defaultBlockState();
				put(x, over.getY(), z, tall.setValue(DoublePlantBlock.HALF, DoubleBlockHalf.LOWER));
				put(x, over.getY() + 1, z, tall.setValue(DoublePlantBlock.HALF, DoubleBlockHalf.UPPER));
			} else if (roll < 0.38 * thick) {
				put(x, over.getY(), z, block("bush"));
			} else if (roll > 1 - 0.03 * thick) {
				// The same flower over a stretch of ground, the way they grow.
				double kind = Noise.unit(Noise.hash(city.seed, Math.floorDiv(across, 9), Math.floorDiv(along, 9), 18));
				put(x, over.getY(), z, block(FLOWERS[(int) (kind * FLOWERS.length)]));
			}
		} else if ((top.is(Blocks.SAND) || top.is(Blocks.RED_SAND)) && roll < 0.03) {
			put(x, over.getY(), z, block(roll < 0.01 ? "dead_bush" : "short_dry_grass"));
		}
	}

	/** Whoever stood where ground went up or a wall now is comes out on top. */
	private void clear() {
		int[] box = CityPlan.turned(city.turn, firstAcross, firstAlong, wide, deep);
		int low = Integer.MAX_VALUE;
		int high = Integer.MIN_VALUE;
		for (int each : city.levels) {
			low = Math.min(low, each);
			high = Math.max(high, each);
		}
		Footing.raised(level, new AABB(city.x + box[0], low - 24, city.z + box[1], city.x + box[0] + box[2], high + 90, city.z + box[1] + box[3]), low - 8);
		if (phase == Phase.GREEN) {
			CivilCraft.LOGGER.info("Lab city {} stands at {} {}, turned {}, on levels {}{}", city.key, city.x, city.z, city.turn, java.util.Arrays.toString(city.levels),
				city.hall ? ", with a ring hall" : "");
		}
	}
}
