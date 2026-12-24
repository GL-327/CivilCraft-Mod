package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.mobs.Loot;
import com.civilcraft.mobs.MobType;
import com.civilcraft.mobs.boss.Move;
import com.civilcraft.mobs.look.Look;
import com.civilcraft.slayer.Body;
import com.civilcraft.stats.Vitals;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Telegraph;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyBoss;
import com.civilcraft.world.copies.Kit;
import com.civilcraft.world.copies.Letter;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Columns;
import com.civilcraft.world.copies.land.Dresser;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import com.civilcraft.world.copies.piece.HangingTerraces;
import com.civilcraft.world.copies.piece.SetPiece;
import com.civilcraft.world.structure.SiteLoot;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.Filterable;
import net.minecraft.world.Container;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.WrittenBookContent;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.block.LecternBlock;
import net.minecraft.world.level.block.entity.LecternBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.Vec3;

/**
 * Copy C11, The Hanging Gardens. Subject: one piece of scenery from the undercroft of B-11, a tree on a lift, painted on one side. A
 * flat river plain with orchard hills and a misty wood, and on it a mountain of twelve terraces 900 across and 240 high that grow a
 * different garden on every plot. The front is real. The back is the other side of the scenery. The one thing only this copy does is
 * the rigging: a bell on a post at the lip of each terrace, and a chain down the wall. Sneak beside one to haul it and the garden
 * on the plot below changes for another. Crops here never need water and ripen faster the higher they stand, so the top terraces,
 * above the cloud, give a crop in seconds.
 */
public final class HangingGardens extends Copy {
	private static final String[] PARTS = {"river_plain", "orchard_hills", "mist_wood", "reed_banks"};
	private static final int LEAF = 0x6FBF4A;
	private static final int AMBER = 0xE8B04A;
	private static final int CANVAS = 0xEFE7D2;
	private static final int CLOUD_LINE = 200;
	private static SetPiece mountain;
	private static Land world;
	private static long worldSeed;
	private static final Map<UUID, Long> TOLD = new HashMap<>();
	private static final Map<UUID, Long> HAULED = new HashMap<>();
	private static final Map<UUID, Long> HINTED = new HashMap<>();
	private static final Map<UUID, Integer> WEIGHTS = new HashMap<>();
	private static Acts acts;
	private static MobType stagehand;
	private static MobType gardener;
	private static MobType body;

	public HangingGardens() {
		super(Letter.C, 11, "The Hanging Gardens", 0x6FBF73);
	}

	@Override
	public String subject() {
		return "one piece of scenery from the undercroft of B-11, a tree on a lift, painted on one side";
	}

	@Override
	public String arrival() {
		return "Reading: damp. Somebody is working ropes a long way up.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:gardens_slate", "cc:gardens_loam", "cc:gardens_trellis");
	}

	@Override
	public String bossPlace() {
		return "gardens_fly_loft";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Plain(seed);
	}

	// the land

	/**
	 * The plain. A flat river plain round the mountain, kept level for 90 blocks and then free to roll: orchard hills in some cells
	 * and in others a wood on ridges and tall pillars of rock that stand up into the mist. A river winds along the far side of the
	 * mountain from the way in.
	 */
	private static final class Plain extends Land {
		private static final int BASE = 60;
		private static final int WATER = 58;
		private final BlockState bed = b("bedrock"), slate = b("cc:gardens_slate"), loam = b("cc:gardens_loam"), grass = b("grass_block"), dirt = b("dirt"), water = b("water"),
			sand = b("sand"), clay = b("clay"), gravel = b("gravel"), mud = b("mud"), tuft = b("short_grass"), fern = b("fern"), cane = b("sugar_cane[age=0]"), lily = b("lily_pad"),
			oak = b("oak_log[axis=y]"), oakLeaves = b("oak_leaves[persistent=true]"), cherry = b("cherry_log[axis=y]"), cherryLeaves = b("cherry_leaves[persistent=true]"),
			jungle = b("jungle_log[axis=y]"), jungleLeaves = b("jungle_leaves[persistent=true]"), willow = b("oak_log[axis=y]"), vine = b("cave_vines_plant[berries=true]"),
			vineEnd = b("cave_vines[age=20,berries=true]"), moss = b("moss_block"), plank = b("spruce_planks"), canvas = b("white_wool"), green = b("green_wool"), lime = b("lime_wool"),
			brown = b("brown_wool"), log = b("stripped_spruce_log[axis=y]"), beam = b("stripped_spruce_log[axis=x]"), lantern = b("lantern"), flowerA = b("cornflower"),
			flowerB = b("poppy"), flowerC = b("dandelion"), flowerD = b("allium"), tall = b("tall_grass[half=lower]"), tallUp = b("tall_grass[half=upper]"), hive = b("bee_nest[facing=south,honey_level=0]");
		private final SetPiece piece;

		Plain(long seed) {
			super(seed);
			piece = HangingTerraces.terraces(seed, BASE, new HangingTerraces.Palette(slate, loam, b("cc:gardens_trellis")));
			mountain = piece;
			world = this;
			worldSeed = seed;
		}

		@Override
		public int seaLevel() {
			return WATER + 1;
		}

		@Override
		public List<SetPiece> pieces() {
			return List.of(piece);
		}

		private double riverZ(int x) {
			int side = piece.z >= 0 ? 1 : -1;
			return piece.z + side * 720 + 110 * Math.sin(x / 460.0 + (seed & 15)) + 40 * Math.sin(x / 150.0);
		}

		private double riverDistance(int x, int z) {
			return Math.abs(z - riverZ(x));
		}

		private double far(int x, int z) {
			double out = Math.max(Math.abs(x - piece.x), Math.abs(z - piece.z)) - HangingTerraces.HALF;
			return Noise.step(96, 760, out);
		}

		private int kind(int x, int z) {
			if (riverDistance(x, z) < 64) {
				return 3;
			}
			return (int) (Noise.cell(seed ^ 1, x, z, 360).roll(1) * 3);
		}

		/** The land's own height before the mountain is set on it. */
		private int own(int x, int z) {
			Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 360);
			int kind = (int) (cell.roll(1) * 3);
			double blend = Noise.step(2, 70, cell.edge()) * far(x, z);
			double h = BASE + 0.6 + 1.1 * Noise.layers(seed ^ 7, x, z, 120, 2);
			if (kind == 1) {
				h += blend * (16 + 26 * Noise.step(-0.3, 0.7, Noise.layers(seed ^ 8, x, z, 190, 3)));
			} else if (kind == 2) {
				Noise.Cell post = Noise.cell(seed ^ 3, x, z, 96);
				double tower = (post.roll(2) > 0.7 ? 1 : 0) * (1 - Noise.step(5, 15, post.distance())) * (70 + 80 * post.roll(3));
				h += blend * (26 + 70 * Noise.ridge(seed ^ 9, x, z, 210)) + blend * tower;
			}
			double river = 1 - Noise.step(22, 60, riverDistance(x, z));
			h = Noise.mix(h, WATER - 4 - 2 * Noise.step(26, 0, riverDistance(x, z)), river);
			return (int) Math.round(h);
		}

		@Override
		public int surface(int x, int z) {
			return piece.surface(x, z, own(x, z));
		}

		@Override
		public int biome(int x, int z) {
			return kind(x, z);
		}

		@Override
		public void column(Column c) {
			int top = own(c.x, c.z), kind = kind(c.x, c.z);
			c.set(c.minY, bed);
			c.fill(c.minY + 1, top - 5, slate);
			c.fill(top - 4, top - 1, kind == 2 && top > BASE + 20 ? slate : loam);
			boolean wet = top < WATER;
			BlockState skin = wet ? (riverDistance(c.x, c.z) < 18 ? gravel : clay) : kind == 3 && top <= WATER + 1 ? sand : kind == 2 && top > BASE + 24 ? moss : grass;
			c.set(top, skin);
			if (wet) {
				c.fill(top + 1, WATER, water);
			}
		}

		@Override
		public void dress(Dresser d) {
			// River plain: meadow, willows by the water and a hive here and there.
			d.scatter(2.4, 0, (x, y, z) -> d.patch(x, y, z, 6, 16, tuft));
			d.scatter(0.9, 0, (x, y, z) -> d.patch(x, y, z, 5, 9, flowerA));
			d.scatter(0.6, 0, (x, y, z) -> d.patch(x, y, z, 5, 8, flowerB));
			d.scatter(0.5, 0, (x, y, z) -> d.patch(x, y, z, 5, 7, flowerC));
			d.scatter(0.06, 0, (x, y, z) -> {
				int height = d.range(5, 7);
				d.post(x, y, z, height, willow);
				d.blob(x, y + height, z, 4.0, 2.2, 4.0, 0.3, true, oakLeaves);
				for (int i = 0; i < 7; i++) {
					d.hang(x + d.range(-3, 3), y + height - 1, z + d.range(-3, 3), d.range(3, 6), vine);
				}
			});
			d.scatter(0.012, 0, (x, y, z) -> flat(d, x, y, z));
			// Orchard hills: rows of cherry and apple trees and hives under them.
			d.scatter(0.55, 1, (x, y, z) -> d.tree(x, y, z, d.range(3, 4), d.range(2.6, 3.2), cherry, cherryLeaves));
			d.scatter(0.55, 1, (x, y, z) -> d.tree(x, y, z, d.range(3, 4), d.range(2.6, 3.2), oak, oakLeaves));
			d.scatter(1.4, 1, (x, y, z) -> d.patch(x, y, z, 5, 10, flowerD));
			d.scatter(1.8, 1, (x, y, z) -> d.patch(x, y, z, 6, 14, tuft));
			d.scatter(0.03, 1, (x, y, z) -> {
				d.post(x, y, z, 2, b("oak_fence"));
				d.set(x, y + 3, z, hive);
			});
			d.scatter(0.015, 1, (x, y, z) -> flat(d, x, y, z));
			// The wood in the mist: tall trees hung with berries and ferns under them.
			d.scatter(0.55, 2, (x, y, z) -> {
				int height = d.range(12, 20);
				d.post(x, y, z, height, jungle);
				d.blob(x, y + height, z, 4.5, 2.6, 4.5, 0.35, true, jungleLeaves);
				for (int i = 0; i < 3; i++) {
					d.hang(x + d.range(-3, 3), y + height - 1, z + d.range(-3, 3), d.range(3, 8), vine);
				}
			});
			d.scatter(2.4, 2, (x, y, z) -> d.patch(x, y, z, 5, 10, fern));
			d.scatter(0.02, 2, (x, y, z) -> {
				d.post(x, y, z, 4, log);
				d.set(x, y + 5, z, lantern);
			});
			// River banks: reeds, lily pads in the shallows.
			d.scatter(1.6, 3, (x, y, z) -> d.post(x, y, z, d.range(1, 3), cane));
			d.scatter(1.0, 3, (x, y, z) -> d.patch(x, y, z, 4, 8, tuft));
			d.scatter(0.08, 3, (x, y, z) -> {
				int height = d.range(5, 7);
				d.post(x, y, z, height, willow);
				d.blob(x, y + height, z, 4.0, 2.0, 4.0, 0.3, true, oakLeaves);
				for (int i = 0; i < 6; i++) {
					d.hang(x + d.range(-3, 3), y + height - 1, z + d.range(-3, 3), d.range(3, 6), vine);
				}
			});
		}

		/** A flat of scenery standing in a field: a tree cut out of boards, green on its front and bare battens on its back, with a brace. */
		private void flat(Dresser d, int x, int y, int z) {
			boolean along = d.range(0, 1) == 0;
			for (int i = -3; i <= 3; i++) {
				int cx = along ? x + i : x, cz = along ? z : z + i;
				int rise = Math.abs(i) <= 1 ? 2 : 0;
				for (int row = 0; row < 9; row++) {
					boolean crown = row >= 3 && row <= 8 && Math.abs(i) <= (row >= 7 ? 1 + (row == 8 ? 0 : 1) : 3) - (row == 3 ? 1 : 0);
					boolean trunk = row < 3 && Math.abs(i) <= 0;
					if (!crown && !trunk) {
						continue;
					}
					d.set(cx, y + 1 + row, cz, plank);
					d.set(cx + (along ? 0 : -1), y + 1 + row, cz + (along ? -1 : 0), trunk ? brown : row % 2 == 0 ? green : lime);
					d.set(cx + (along ? 0 : 1), y + 1 + row, cz + (along ? 1 : 0), (row + i) % 3 == 0 ? beam : canvas);
				}
				if (rise > 0 && i == 0) {
					d.set(along ? x : x + 2, y + 1, along ? z + 2 : z, log);
					d.set(along ? x : x + 2, y + 2, along ? z + 2 : z, log);
				}
			}
		}
	}

	// what is in the air

	/**
	 * Once a second for each person. Mist off the falls, crops that ripen faster the higher they stand, a word on crossing the cloud
	 * line, the bells and chains of the rigging, and now and then something wrong: a terrace that was not there, applause from far
	 * below the plain and a painted bird that flaps once.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		SetPiece m = mountain;
		if (m == null) {
			return;
		}
		crops(player, level);
		if (!m.outer().grow(60).covers((int) player.getX(), (int) player.getZ())) {
			return;
		}
		mist(player, level);
		cloudLine(player);
		rigging(player, level, m);
		dressPlaces(player, level, m);
		strange(player, level, m);
	}

	/** Crops within reach never need water and ripen at a rate that climbs with height: slow at the foot, about one stage a second at the top. */
	private static void crops(ServerPlayer player, ServerLevel level) {
		BlockPos at = player.blockPosition();
		double chance = 0.12 + 0.8 * Math.clamp((player.getY() - 60) / 240.0, 0, 1);
		BlockPos.MutableBlockPos spot = new BlockPos.MutableBlockPos();
		for (int tries = 0; tries < 40; tries++) {
			spot.set(at.getX() + level.getRandom().nextInt(25) - 12, at.getY() + level.getRandom().nextInt(7) - 3, at.getZ() + level.getRandom().nextInt(25) - 12);
			BlockState state = level.getBlockState(spot);
			if (state.getBlock() instanceof CropBlock crop && level.getRandom().nextDouble() < chance && !crop.isMaxAge(state)) {
				level.setBlock(spot, crop.getStateForAge(crop.getAge(state) + 1), 2);
				Sfx.burst(level, Vec3.atCenterOf(spot), ParticleTypes.HAPPY_VILLAGER, 2, 0.2);
				BlockState below = level.getBlockState(spot.below());
				if (below.is(Blocks.FARMLAND) && below.getValue(BlockStateProperties.MOISTURE) < 7) {
					level.setBlock(spot.below(), below.setValue(BlockStateProperties.MOISTURE, 7), 2);
				}
			}
		}
	}

	private static void mist(ServerPlayer player, ServerLevel level) {
		BlockPos at = player.blockPosition();
		BlockPos.MutableBlockPos spot = new BlockPos.MutableBlockPos();
		int shown = 0;
		for (int tries = 0; tries < 60 && shown < 6; tries++) {
			spot.set(at.getX() + level.getRandom().nextInt(41) - 20, at.getY() + level.getRandom().nextInt(25) - 12, at.getZ() + level.getRandom().nextInt(41) - 20);
			if (level.getBlockState(spot).is(Blocks.WATER) && level.getBlockState(spot.below()).is(Blocks.WATER) && level.getBlockState(spot.above()).isAir()) {
				continue;
			}
			if (level.getBlockState(spot).is(Blocks.WATER) && level.getBlockState(spot.below()).isAir()) {
				Vec3 foot = Vec3.atCenterOf(spot).add(0, -0.4, 0);
				Sfx.burst(level, foot, ParticleTypes.CLOUD, 3, 0.15);
				Sfx.burst(level, foot, ParticleTypes.FALLING_WATER, 5, 0.3);
				shown++;
			}
		}
		if (shown > 0 && level.getRandom().nextInt(4) == 0) {
			Acts.sound(level, player.position(), "weather.rain", 0.35f, 1.4);
		}
	}

	private static void cloudLine(ServerPlayer player) {
		long now = player.level().getGameTime();
		boolean above = player.getY() > CLOUD_LINE;
		Long last = TOLD.get(player.getUUID());
		if (above && (last == null || last < 0)) {
			TOLD.put(player.getUUID(), now);
			Txt.actionBar(player, "&fAbove the cloud. The sun is out and the crops come up in seconds.");
		} else if (!above && last != null && last >= 0) {
			TOLD.put(player.getUUID(), -1L);
		}
	}

	// the rigging

	private void rigging(ServerPlayer player, ServerLevel level, SetPiece m) {
		int front = HangingTerraces.front(m.x, m.z);
		for (int k = 1; k < HangingTerraces.LEVELS; k++) {
			int[] spot = HangingTerraces.ropeSpot(front, k);
			double dx = player.getX() - (m.x + spot[0] + 0.5), dz = player.getZ() - (m.z + spot[2] + 0.5), dy = player.getY() - (m.base + spot[1]);
			if (Math.hypot(dx, dz) > 3.2 || Math.abs(dy) > 3) {
				continue;
			}
			long now = level.getGameTime();
			if (player.isShiftKeyDown()) {
				Long last = HAULED.get(player.getUUID());
				if (last == null || now - last > 100) {
					HAULED.put(player.getUUID(), now);
					haul(player, level, m, front, k);
				}
			} else {
				Long last = HINTED.get(player.getUUID());
				if (last == null || now - last > 1200) {
					HINTED.put(player.getUUID(), now);
					Txt.actionBar(player, "&7A bell on a post and a chain down the wall. Sneak beside it to haul. The garden on the terrace below changes.");
				}
			}
			return;
		}
	}

	/** The plot of beds below a rope is swapped for another kind of garden, grown on the spot. */
	private void haul(ServerPlayer player, ServerLevel level, SetPiece m, int front, int k) {
		int ring = k - 1, side = HangingTerraces.stairSide(front, k), seg = Math.floorDiv(HangingTerraces.stairAt(k) + 24 + HangingTerraces.HALF, HangingTerraces.PLOT);
		int old = HangingTerraces.kindOf(worldSeed, m.x, m.z, ring, side, seg);
		int next = (old + 1 + level.getRandom().nextInt(HangingTerraces.KINDS - 1)) % HangingTerraces.KINDS;
		HangingTerraces.swap(worldSeed, ring, side, seg, next);
		int[] area = HangingTerraces.plotColumns(m.x, m.z, ring, side, seg);
		int low = level.getMinY(), height = level.getHeight(), h = m.base + HangingTerraces.height(ring);
		for (int x = area[0]; x <= area[2]; x++) {
			for (int z = area[1]; z <= area[3]; z++) {
				BlockState[] column = Columns.one(world, x, z, low, height);
				for (int y = h - 3; y <= Math.min(h + 26, low + height - 1); y++) {
					BlockPos pos = new BlockPos(x, y, z);
					BlockState want = column[y - low];
					if (level.getBlockState(pos) != want) {
						level.setBlock(pos, want, Block.UPDATE_CLIENTS);
					}
				}
			}
		}
		player.addTag("gardens_up_" + next);
		Vec3 at = new Vec3((area[0] + area[2]) / 2.0 + 0.5, h + 3, (area[1] + area[3]) / 2.0 + 0.5);
		Sfx.burst(level, at, ParticleTypes.CHERRY_LEAVES, 60, 3.5);
		Acts.sound(level, at, "block.chain.break", 1.8, 0.7);
		Acts.sound(level, at, "block.bell.use", 1.6, 0.8);
		Acts.sound(level, at, "block.wool.place", 1.8, 0.6);
		Txt.actionBar(player, "&aThe terrace below was " + HangingTerraces.KIND_NAMES[old] + ". It is " + HangingTerraces.KIND_NAMES[next] + " now.");
	}

	// the three named places

	/** The list on the gardener's bench, the camp behind the scenery and the tree on its lift are dressed the first time anyone comes near. */
	private void dressPlaces(ServerPlayer player, ServerLevel level, SetPiece m) {
		BlockPos thin = m.zone("thin"), post = m.zone("post"), subject = m.zone("subject");
		if (thin != null && near(player, thin, 20)) {
			BlockPos lectern = thin.below();
			if (level.isLoaded(lectern) && level.getBlockState(lectern).is(Blocks.LECTERN)) {
				bookOn(level, lectern, "The List of Plants", List.of("Apple, from the east. Pear, from the east. Plum, from the east and a day late.",
					"Rose, red. Rose, red and white. Rose, a colour the copyist had no word for and drew instead.",
					"Vine, grape, black. Vine, grape, green. Vine, a plant we were sent without a name. It is the one that climbs.",
					"The last line says see overleaf. There is no overleaf. The scroll is rolled and tagged and it is on the bench."));
			}
		}
		if (post != null && near(player, post, 24)) {
			dressPost(level, player, m, post);
		}
		if (subject != null && near(player, subject, 24) && !level.getBlockState(subject.offset(3, 0, 0)).is(Blocks.LECTERN)) {
			level.setBlock(subject.offset(3, 0, 0), Blocks.LECTERN.defaultBlockState().setValue(LecternBlock.FACING, Direction.NORTH).setValue(LecternBlock.HAS_BOOK, true), Block.UPDATE_ALL);
			bookOn(level, subject.offset(3, 0, 0), "The Tree", List.of("It stands on a lift. The lift is up. It was meant to go down with the tree on it and come up in the second act.",
				"Walk round it. The front is a tree. The back is three battens and a brace and a name chalked in a hand nobody here can read.",
				"It cost more than the actors. It is the only thing in the building anybody ever clapped."));
			level.setBlock(subject.offset(-3, 0, 0), Blocks.CHEST.defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.NORTH), Block.UPDATE_ALL);
			if (level.getBlockEntity(subject.offset(-3, 0, 0)) instanceof Container container) {
				SiteLoot.fill(container, "gardens_subject", "gardens_subject", level.getRandom());
			}
		}
	}

	private static boolean near(ServerPlayer player, BlockPos at, int range) {
		return Math.abs(player.getX() - at.getX()) < range && Math.abs(player.getZ() - at.getZ()) < range && Math.abs(player.getY() - at.getY()) < 14;
	}

	private void dressPost(ServerLevel level, ServerPlayer player, SetPiece m, BlockPos post) {
		boolean alongX = (HangingTerraces.front(m.x, m.z) + 2 & 1) == 1;
		BlockPos lectern = post, chest = alongX ? post.offset(-3, 0, 0) : post.offset(0, 0, -3);
		StringBuilder listed = new StringBuilder();
		int count = 0;
		for (int i = 0; i < HangingTerraces.KINDS; i++) {
			if (player.entityTags().contains("gardens_up_" + i)) {
				listed.append(count++ > 0 ? ", " : "").append(HangingTerraces.KIND_NAMES[i]);
			}
		}
		String came = count == 0 ? "Nothing has come up yet. We have not found a rope we trusted." : "Come up so far: " + listed + ". That is " + count + " of " + HangingTerraces.KINDS + ".";
		if (!level.getBlockState(lectern).is(Blocks.LECTERN)) {
			level.setBlock(lectern, Blocks.LECTERN.defaultBlockState().setValue(LecternBlock.FACING, Direction.SOUTH).setValue(LecternBlock.HAS_BOOK, true), Block.UPDATE_ALL);
			level.setBlock(chest, Blocks.CHEST.defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.SOUTH), Block.UPDATE_ALL);
			if (level.getBlockEntity(chest) instanceof Container container) {
				SiteLoot.fill(container, "gardens_post", "gardens_post", level.getRandom());
			}
		}
		bookOn(level, lectern, "The Log", List.of("Day one. We went up to find the top. The top is behind the second terrace. We did not mean to look behind it.",
			"Day two. Every garden is a flat. It is painted so well from the front that we stood in it and ate the fruit. The fruit was real. That is the part we cannot explain.",
			came, "Last entry. The top is one more terrace. It was one more terrace yesterday as well."));
	}

	private static void bookOn(ServerLevel level, BlockPos lectern, String title, List<String> pages) {
		if (level.getBlockEntity(lectern) instanceof LecternBlockEntity block) {
			List<Filterable<Component>> text = pages.stream().map(page -> Filterable.passThrough((Component) Component.literal(page))).toList();
			ItemStack stack = new ItemStack(Items.WRITTEN_BOOK);
			stack.set(DataComponents.WRITTEN_BOOK_CONTENT, new WrittenBookContent(Filterable.passThrough(title), "unsigned", 0, text, true));
			block.setBook(stack);
		}
	}

	// small wrong things

	private void strange(ServerPlayer player, ServerLevel level, SetPiece m) {
		int roll = level.getRandom().nextInt(900);
		Vec3 here = player.position();
		if (roll < 2) {
			for (int i = 0; i < 26; i++) {
				Vec3 at = here.add(level.getRandom().nextInt(31) - 15, -50 - level.getRandom().nextInt(20), level.getRandom().nextInt(31) - 15);
				Tasks.later(i * 3 + level.getRandom().nextInt(4), () -> Acts.sound(level, at, "block.wool.hit", 1.6, 1.4 + level.getRandom().nextDouble() * 0.5));
			}
			Txt.actionBar(player, "&7Applause, from a long way below.");
		} else if (roll < 4 && here.y > m.base + HangingTerraces.RISE) {
			Acts.sound(level, here.add(0, 6, 0), "block.chain.place", 1.8, 0.6);
			Acts.sound(level, here.add(0, 12, 0), "block.wooden_trapdoor.close", 1.6, 0.5);
			Txt.actionBar(player, "&7Somewhere over you a rope runs through a pulley. A terrace is lower than it was.");
		} else if (roll < 6) {
			Vec3 flap = here.add(level.getRandom().nextInt(13) - 6, 3, level.getRandom().nextInt(13) - 6);
			Sfx.burst(level, flap, ParticleTypes.CLOUD, 8, 0.12);
			Acts.sound(level, flap, "entity.parrot.fly", 0.8, 1.6);
			Txt.actionBar(player, "&7A painted bird on a flat flaps its wings once and is still.");
		}
	}

	// what is made here

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("gardens_slate", "Backdrop Slate", 1.8, 0, "Grey stone cut thin and painted on one face. The paint is the better part.");
		kit.block("gardens_loam", "Stage Loam", 0.6, 0, "Rich black soil that has been sieved. It was real soil once. It still is, and it has never been dug into.");
		kit.block("gardens_trellis", "Trellis Timber", 1.2, 0, "Thin lath in a diamond lattice. Something green is growing through it that was not planted.");
		kit.ore("gardens_trellisite", "Trellisite", 0, 0, 58, 0, Items.RAW_COPPER, "Green stone with a lattice of pale veins. It grows a little while you hold it.");
		kit.ore("gardens_mistsilver", "Mistsilver", 1, -30, 52, 0, Items.RAW_IRON, "Silver that is always damp. It beads on the outside and is dry in the middle.");
		kit.ore("gardens_flatstone", "Flatstone", 2, -64, 40, 1, Items.RAW_GOLD, "Stone with one painted face and one plain. Whichever way up you put it, it is the other face you wanted.");
		kit.ore("gardens_cascade_copper", "Cascade Copper", 3, -64, 20, 2, Items.RAW_COPPER, "Copper in long green falls down the rock. The metal is still moving. It will take your arm off at the pace of a clock.");
		kit.part("gardens_cue_sheet", "Cue Sheet", Items.PAPER, "A strip of paper with the order of everything that was meant to move. Every cue is marked go. Nobody called any.");

		kit.armour("gardens_espalier", "Espalier Suit", new String[] {"Hanging Basket", "Trellis Ribs", "Batten Leggings", "Potting Boots"}, 0x5FA34A, 1.0,
				"Ribs of green trellis over the body with vines growing through them and flowering. The back is a painted flat, a garden from the front and bare battens and a stage weight from behind. The helmet is a hanging basket worn upside down with ferns over the brim.",
				HEALTH, 45, DEFENSE, 25)
			.two("Pruned. +50 Defense and +20 Health.", DEFENSE, 50, HEALTH, 20)
			.four("Climbing: above the cloud you mend 1% of your health every second.", STRENGTH, 30)
			.always(player -> {
				if (player.getY() > CLOUD_LINE && Gear.setForm(player, "gardens_espalier") > 0) {
					Acts.heal(player, 0.01);
				}
			})
			.on(1, Kit.onHurt("Painted Flat", 12, "With the whole set worn, an enemy that hits you from within three blocks has the flat dropped on it. It is cut for 220 and slowed hard for two seconds.", (player, attacker) -> {
				if (Gear.setForm(player, "gardens_espalier") <= 0 || attacker.distanceToSqr(player) > 9) {
					return;
				}
				act.strike(player, attacker, 220);
				if (!Gear.resistsControl(attacker)) {
					Gear.slow(attacker, 90, 40);
				}
				Sfx.burst(player.level(), attacker.position().add(0, 1, 0), ParticleTypes.CHERRY_LEAVES, 24, 0.6);
				Acts.sound(player, "block.wool.break", 1.4, 0.6);
			})).winged().make();

		kit.gear("gardens_pruning_sabre", "Pruning Sabre", ItemKind.SWORD, true, "A long curved blade for taking back whatever the garden has done. It is never done. The edge has never needed sharpening.",
			List.of(Kit.click("Prune", 60, 8, "A cut runs ten blocks by four. Everything it crosses takes 250 and is slowed almost to a stop for two seconds.", player -> {
				act.lance(player, LEAF, 10, 4, 250).forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Gear.slow(each, 95, 40);
					}
				});
				Acts.sound(player, "item.axe.strip", 1.4, 0.8);
			})), DAMAGE, 205, STRENGTH, 80, CRIT_DAMAGE, 40, SPEED, 8);
		kit.gear("gardens_trellis_bow", "Trellis Bow", ItemKind.BOW, false, "A bow of lath and green twine. The arrows climb whatever they hit and are very hard to remove.",
			List.of(Kit.swing("Climbing Shot", 40, 6, "A bolt trailing vine goes where you look, within twenty six blocks. After a moment the ground there, four blocks wide, takes 270 and everything in it is slowed hard for three seconds.", player -> {
				Vec3 at = Acts.aim(player, 26);
				act.blast(player, at, LEAF, 4, 20, 270, hit -> hit.forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Gear.slow(each, 80, 60);
					}
				}));
				Sfx.line(player.level(), player.getEyePosition(), at.add(0, 2, 0), ParticleTypes.COMPOSTER, 1.0);
				Acts.sound(player, "item.crossbow.shoot", 1.2, 1.2);
			})), DAMAGE, 170, STRENGTH, 70, CRIT_CHANCE, 15, CRIT_DAMAGE, 60);
		kit.gear("gardens_sandbag", "Sandbag", ItemKind.MACE, false, "A canvas bag of wet sand on a short haft. They hung two hundred of these over the stage. One of them is here and it is not the heaviest.",
			List.of(Kit.onHit("Drop Weight", 0, "Every third hit drops the weight. The target is cut for 280 and thrown a block into the air.", (player, target) -> {
				int n = WEIGHTS.merge(player.getUUID(), 1, Integer::sum);
				if (n >= 3) {
					WEIGHTS.put(player.getUUID(), 0);
					act.strike(player, target, 280);
					if (!Gear.resistsControl(target)) {
						target.setDeltaMovement(target.getDeltaMovement().x, 0.8, target.getDeltaMovement().z);
						target.needsSync = true;
					}
					Acts.sound(player, "block.sand.break", 1.4, 0.5);
				}
			})), DAMAGE, 200, STRENGTH, 90, DEFENSE, 20);
		kit.gear("gardens_batten_pole", "Batten Pole", ItemKind.SPEAR, false, "A long pole of the kind that holds a flat up. It is surprisingly good at the other thing a flat does.",
			List.of(Kit.click("Flat Down", 55, 8, "A painted flat falls where you look, within twenty two blocks. After a moment the ground there, five blocks wide, takes 330.", player -> {
				Vec3 at = Acts.aim(player, 22);
				act.blast(player, at, CANVAS, 5, 25, 330, hit -> {
					Sfx.line(player.level(), at.add(0, 14, 0), at, ParticleTypes.CLOUD, 0.8);
					Acts.sound(player.level(), at, "block.wool.break", 1.8, 0.5);
				});
			})), DAMAGE, 185, STRENGTH, 85, SPEED, 10);
		kit.gear("gardens_watering_can", "Watering Can", ItemKind.STAFF, false, "Green tin with a rose on the spout. It rains for as long as it is tilted and it is never empty, and nothing here has ever been dry.",
			List.of(Kit.click("Rain", 80, 12, "A cone of fine rain runs nine blocks. Everything in it is cut for two and a fifth times your hit and slowed for three seconds, and you mend 3% of your health.", player -> {
				Acts.sweep(player, 0x9FD8F2, 9, 55, 2.2, 0.4).forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Gear.slow(each, 50, 60);
					}
				});
				Acts.heal(player, 0.03);
				Acts.sound(player, "weather.rain", 1.4, 1.2);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "gardens_dibber_pick", "Mattock", "A broad heavy hoe on the end of a pick. It breaks stone and then turns it over and tells it to rest.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "gardens_billhook", "Billhook", "A hooked chopper for hedges. It makes a sound like scissors and a tree falls down.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "gardens_trowel", "Trowel", "Small and bright. It digs a hole exactly the size of what you meant to put in it.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "gardens_hand_fork", "Hand Fork", "Three tines and a wooden grip. It has loosened the same patch of soil many times and the soil has not minded.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "gardens_fly_rod", "Fly Rod", "Cut for the fly gallery, where it was used to bring down whatever had got caught up there. It also catches fish.", null, INTELLIGENCE, 20);

		kit.charm("gardens_sandbag_charm", "Sandbag Charm", Items.STRING, "A canvas bag the size of a fist on a loop of cord. It keeps whatever it is tied to where it was put.",
			"Above the cloud you have 60 more Strength and 60 more Defense.", player -> {
				if (player.getY() > CLOUD_LINE) {
					act.buff(player, "gardens_sandbag", 1.5, STRENGTH, 60, DEFENSE, 60);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("gardens_plant_label", "Plant Label", Items.STICK, "A wooden label on a wire, with the name of a plant written on it in a hand that has never grown one.",
			"While you stand on grass or moss you have 45 more Health and 30 more Defense.", player -> {
				BlockState under = player.level().getBlockState(player.blockPosition().below());
				if (under.is(Blocks.GRASS_BLOCK) || under.is(Blocks.MOSS_BLOCK)) {
					act.buff(player, "gardens_label", 1.5, HEALTH, 45, DEFENSE, 30);
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("gardens_cascade_plum", "Cascade Plum", Items.SWEET_BERRIES, "A dark plum that grows where a fall lands. It is cold and wet and the stone is always loose.", "Eat",
			"Heals 30% of your health and gives 55 more Defense for 25 seconds.", 25, player -> {
				Acts.heal(player, 0.30);
				act.buff(player, "gardens_plum", 25, DEFENSE, 55);
			}, "minecraft:sweet_berries", 2, "minecraft:sugar", 1);
		kit.food("gardens_mist_pear", "Mist Pear", Items.MELON_SLICE, "A pale pear that only ripens above the cloud. It tastes of the cloud, which is mostly a cold wet nothing and quite pleasant.", "Eat",
			"Heals 20% of your health and gives 45 more Speed and 60 more Intelligence for 25 seconds.", 30, player -> {
				Acts.heal(player, 0.20);
				act.buff(player, "gardens_pear", 25, SPEED, 45, INTELLIGENCE, 60);
			}, "minecraft:glow_berries", 2, "minecraft:honey_bottle", 1);
		kit.odd("gardens_pulley", "Rigging Pulley", Items.LEAD, "A wooden block with a brass wheel and a hook. Hang a hundred weights on it and it will lift them and say nothing.",
			Kit.click("Haul", 40, 20, "Everything within twelve blocks is hauled in to you, cut for 150 and slowed for two seconds. You have 90 more Strength for six seconds.", player -> {
				Vec3 at = player.position();
				Gear.nearby(player.level(), at, 12, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 150);
					if (!Gear.resistsControl(each)) {
						Gear.slow(each, 90, 40);
					}
				});
				Acts.pull(player, at, 12, 1.1);
				act.buff(player, "gardens_pulley", 6, STRENGTH, 90);
				Sfx.circle(player.level(), at.add(0, 0.3, 0), 12, ParticleTypes.CRIT, 40);
				Acts.sound(player, "block.chain.place", 1.6, 0.6);
			}));

		creatures(kit);
		site("gardens_potting_shed", "The Potting Shed", 4, "gardens_stagehand", "gardens_gardener", "gardens_gardener");
		site("gardens_pump_house", "The Pump House", 3, "gardens_gardener", "gardens_stagehand", "gardens_stagehand");
		site("gardens_prop_store", "The Prop Store", 3, "gardens_stagehand", "gardens_stagehand", "gardens_gardener");
		kit.loot("gardens_potting_shed", Loot.drop("minecraft:wheat_seeds", 4, 12, 0.8), Loot.drop("gardens_cascade_plum", 1, 3, 0.6), Loot.rare("gardens_plant_label", 0.02));
		kit.loot("gardens_pump_house", Loot.drop("minecraft:copper_ingot", 2, 6, 0.7), Loot.drop("gardens_mist_pear", 1, 3, 0.6), Loot.rare("gardens_sandbag_charm", 0.02));
		kit.loot("gardens_prop_store", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("gardens_cascade_plum", 1, 2, 0.6));
		kit.loot("gardens_fly_loft", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("gardens_mist_pear", 2, 4, 0.8));
		kit.loot("gardens_post", Loot.drop("minecraft:paper", 4, 9, 0.9), Loot.drop("gardens_cascade_plum", 2, 4, 0.8), Loot.drop("gardens_mist_pear", 1, 3, 0.7));
		kit.loot("gardens_subject", Loot.drop("minecraft:paper", 2, 6, 0.9), Loot.drop("gardens_mist_pear", 1, 2, 0.8), Loot.drop("gardens_cascade_plum", 1, 3, 0.8));
	}

	private void creatures(Kit kit) {
		stagehand = kit.creature(MobType.define("gardens_stagehand", EntityTypes.ZOMBIE).name("Stagehand").hp(22).speed(0.85).every(100, mob -> {
			// It throws a loop of rope along the ground. The line is the rope. Step off it.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 9 && player.distanceToSqr(mob) < 400) {
				Vec3 from = mob.position(), to = player.position();
				Telegraph.line((ServerLevel) mob.level(), from, to, 1.6, 30, 0xB8A27A).onFire(() -> {
					if (player.isAlive() && near(from, to, player.position()) <= 1.4) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.05).knockback(0));
						Acts.effect(player, MobEffects.SLOWNESS, 2, 3);
					}
				});
				Acts.sound(mob, "item.lead.tied", 1.2, 0.8);
			}
		}), Look.suit("gardens_stagehand").withHead());
		gardener = kit.creature(MobType.define("gardens_gardener", EntityTypes.HUSK).name("Hedge Gardener").hp(26).speed(0.8).every(120, mob -> {
			// It clips a circle at the spot where you stand. The green ring is the shears. Stay out of it.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 196) {
				Vec3 at = player.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 2.8, 30, LEAF).onFire(() -> {
					Sfx.circle((ServerLevel) mob.level(), at.add(0, 0.3, 0), 2.8, ParticleTypes.COMPOSTER, 24);
					if (player.isAlive() && player.position().distanceTo(at) <= 2.8) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.07).knockback(0.6));
					}
				});
				Acts.sound(mob, "entity.sheep.shear", 1.2, 1.2);
			}
		}), Look.suit("gardens_gardener").withHead());
		MobType marshal = kit.creature(MobType.define("gardens_marshal", EntityTypes.VINDICATOR).name("Gridiron Marshal").hp(44).speed(1.0).scale(1.15)
			.equip(EquipmentSlot.MAINHAND, "minecraft:stick").every(60, mob -> {
				// It swings the batten pole along a line to clear the walk. Step off the line.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 16 && player.distanceToSqr(mob) < 400) {
					Vec3 from = mob.position(), to = player.position();
					Telegraph.line((ServerLevel) mob.level(), from, to, 2.0, 36, 0x7A5A38).onFire(() -> {
						if (player.isAlive() && near(from, to, player.position()) <= 1.6) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.09).knockback(0.9));
						}
					});
					Acts.sound(mob, "item.armor.equip_leather", 1.2, 0.8);
				}
			}), Look.suit("gardens_marshal").withHead());
		local(stagehand, 6);
		local(gardener, 5);
		hunter(marshal);
		body = kit.creature(CopyBoss.body("gardens_flyman", "The Flyman", EntityTypes.ZOMBIE, 2.3), null);
	}

	/** How far a point is from the line between two others. */
	private static double near(Vec3 a, Vec3 b, Vec3 p) {
		Vec3 ab = b.subtract(a);
		double len = ab.lengthSqr();
		double t = len < 1.0E-6 ? 0 : Math.clamp(p.subtract(a).dot(ab) / len, 0, 1);
		return a.add(ab.scale(t)).distanceTo(p);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new Flyman(this, level, centre, participants);
	}

	/**
	 * The Flyman: a thin figure in black that works the ropes, thirty blocks of line going up from his hands into the gridiron. He
	 * drops weights on the floor and lowers whole flats, swaps the ground under people for the other side of the room and, in
	 * the second half, lets the scenery come down. After the scenery he is tangled in his own lines for five seconds and takes a great deal.
	 */
	private static final class Flyman extends CopyBoss {
		private long tangledUntil;

		Flyman(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("gardens_sandbag_charm", 0.06), rare("gardens_plant_label", 0.06));
			basicAttack(pct(8), 1.8);
			move(circles("Counterweight", AMBER, 3.4, 12, null, target -> {
				List<Vec3> spots = new ArrayList<>(everyone());
				spots.addAll(round(target.position(), 2, 4.5, boss().getRandom().nextDouble() * 6));
				return spots;
			}), 1.5, 9);
			move(flatDown(), 1.7, 12);
			move(sceneChange(), 1.8, 14);
			move(lanes("Hauled Line", 0xB8A27A, 3.0, 13, target -> {
				Vec3 mid = boss().position();
				double turn = boss().getRandom().nextDouble() * Math.PI;
				List<Vec3> ends = new ArrayList<>();
				for (int i = 0; i < 2; i++) {
					double a = turn + Math.PI * i / 2;
					ends.add(mid.add(Math.cos(a) * 22, 0, Math.sin(a) * 22));
					ends.add(mid.add(-Math.cos(a) * 22, 0, -Math.sin(a) * 22));
				}
				return ends;
			}), 1.4, 9);
			move(sceneryDown().fromPhase(2), 2.0, 16);
			move(gridiron().fromPhase(2), 1.9, 12);
			phase(0.5, () -> {
				say("&aA rope slips in the gridiron. Things start to come down.");
				call(stagehand, 2, 10);
			});
			phase(0.25, () -> {
				say("&aThe whole house is hung from one line, and he has hold of it.");
				call(gardener, 2, 10);
			});
		}

		@Override
		protected double damageTakenScale() {
			return level().getGameTime() < tangledUntil ? 1.7 : 0.55;
		}

		/** Three flats come down across the floor in parallel lanes, each five wide, aimed at three of the people there. */
		private Move flatDown() {
			return Move.of("Flat Down", (fight, target, windup) -> {
				List<Vec3> aim = new ArrayList<>(everyone());
				if (aim.isEmpty()) {
					aim.add(target.position());
				}
				double turn = boss().getRandom().nextDouble() * Math.PI;
				Vec3 along = new Vec3(Math.cos(turn), 0, Math.sin(turn));
				for (int i = 0; i < 3; i++) {
					Vec3 at = aim.get(i % aim.size());
					Vec3 from = at.subtract(along.scale(14)), to = at.add(along.scale(14));
					Telegraph mark = Telegraph.line(level(), from, to, 5.0, (int) windup + i * 12, CANVAS);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(15), 1.4, from);
						Sfx.line(level(), from.add(0, 1.2, 0), to.add(0, 1.2, 0), ParticleTypes.CLOUD, 1.4);
						Acts.sound(level(), at, "block.wool.break", 2.0, 0.5);
					});
				}
				Acts.sound(boss(), "block.chain.place", 3, 0.5);
			});
		}

		/** A ring under each person. Whoever is still in it when it lands is cut and put on the other side of the room. */
		private Move sceneChange() {
			return Move.of("Change of Scene", (fight, target, windup) -> {
				say("&aThe lights go down.");
				for (Vec3 at : everyone()) {
					Telegraph mark = Telegraph.circle(level(), at, 3.4, (int) windup, LEAF);
					fight.mark(mark, () -> {
						Vec3 mid = centre();
						for (ServerPlayer player : fight.hit(mark, pct(9), 0.2, at)) {
							Vec3 over = mid.add(mid.subtract(player.position()).multiply(0.85, 0, 0.85));
							Sfx.burst(level(), player.position().add(0, 1, 0), ParticleTypes.CHERRY_LEAVES, 30, 0.8);
							player.teleportTo(over.x, player.getY(), over.z);
							Sfx.burst(level(), over.add(0, 1, 0), ParticleTypes.CHERRY_LEAVES, 30, 0.8);
						}
						Acts.sound(boss(), "block.wool.place", 2, 0.7);
					});
				}
			});
		}

		/** Four lines of scenery come down through the middle, one after another. After the last he is tangled and holds still for five seconds. */
		private Move sceneryDown() {
			return Move.of("Scenery Down", (fight, target, windup) -> {
				say("&aThe lines are cut. The scenery comes down. He is caught in it.");
				Vec3 mid = boss().position();
				double turn = boss().getRandom().nextDouble() * Math.PI * 2;
				for (int i = 0; i < 4; i++) {
					double a = turn + i * Math.PI / 4;
					Vec3 from = mid.add(Math.cos(a) * 24, 0, Math.sin(a) * 24), to = mid.add(-Math.cos(a) * 24, 0, -Math.sin(a) * 24);
					Telegraph mark = Telegraph.line(level(), from, to, 3.6, (int) windup + i * 14, 0xC24A38);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(14), 1.2, mid);
						Sfx.line(level(), from.add(0, 1, 0), to.add(0, 1, 0), ParticleTypes.CRIT, 1.2);
					});
				}
				tangledUntil = level().getGameTime() + (long) windup + 4 * 14 + 20 * 5;
				Acts.sound(boss(), "block.chain.break", 3, 0.5);
			});
		}

		/** The gridiron comes down in two rings: the ground close to him and the ground well away are safe. */
		private Move gridiron() {
			return Move.of("Gridiron", (fight, target, windup) -> {
				Vec3 at = boss().position();
				for (int i = 0; i < 2; i++) {
					Telegraph mark = Telegraph.ring(level(), at, 3.5 + i * 9, 8 + i * 9, (int) windup + i * 20, AMBER);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(16), 1.0, at);
						Sfx.circle(level(), at.add(0, 0.3, 0), 17, ParticleTypes.CRIT, 40);
					});
				}
				Acts.sound(boss(), "block.anvil.land", 3, 0.5);
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState black = Blk.of("black_concrete"), grey = Blk.of("gray_concrete"), rope = Blk.of("spruce_planks"), weight = Blk.of("iron_block"), white = Blk.of("white_concrete"),
				line = Blk.of("stripped_spruce_log[axis=y]");
			Body man = Body.on(boss())
				.block(black, -0.8, 0.0, 0, 1.2f, 9.0f, 1.2f).block(black, 0.8, 0.0, 0, 1.2f, 9.0f, 1.2f).block(black, 0, 9.0, 0, 3.4f, 7.0f, 1.8f).block(black, 0, 16.0, 0, 2.2f, 2.2f, 2.2f)
				.block(white, -0.5, 16.8, -1.12f, 0.5f, 0.5f, 0.1f).block(white, 0.5, 16.8, -1.12f, 0.5f, 0.5f, 0.1f).block(black, 0, 18.4, 0, 3.6f, 0.5f, 3.6f).block(black, 0, 19.0, 0, 2.0f, 1.2f, 2.0f)
				.block(black, -3.2, 11.0, 0, 5.0f, 0.9f, 0.9f).block(black, 3.2, 11.0, 0, 5.0f, 0.9f, 0.9f).block(grey, -5.0, 8.0, 0, 0.9f, 5.0f, 0.9f).block(grey, 5.0, 8.0, 0, 0.9f, 5.0f, 0.9f)
				.block(line, -5.0, 14.0, 0, 0.3f, 22.0f, 0.3f).block(line, 5.0, 14.0, 0, 0.3f, 22.0f, 0.3f).block(line, 0, 21.0, 0, 0.3f, 12.0f, 0.3f)
				.block(weight, -5.0, 5.0, 0, 1.6f, 1.6f, 1.6f).block(weight, 5.0, 5.0, 0, 1.6f, 1.6f, 1.6f).block(rope, 0, 28.0, 0, 11.0f, 0.6f, 0.6f);
			man.start();
			onCleanup(man::stop);
		}
	}
}
