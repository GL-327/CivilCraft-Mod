package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.CustomItems;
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
import com.civilcraft.world.copies.land.Dresser;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;

/**
 * Copy F7, Fallen Off. Subject: one part fallen from a machine in E7. The whole land is that one part trying to be the machine it came
 * off: hills of nuts and washers, plains of shavings in curls, yards where girders stand up and fall down again. The one thing only this
 * copy does is to build with what is dropped on it. Parts left lying together are taken up and made into something that works.
 */
public final class FallenOff extends Copy {
	private static final String USED = "fallenoff_used";
	private static final String SEEN = "fallenoff_seen";
	private static final int MAX_PARTS = 12;
	private static final Set<String> TURNS = Set.of("piston", "anvil", "grindstone", "iron_chain", "polished_basalt", "lightning_rod");
	/** What somebody dropped, kept so that it can turn up in a wall on a later visit. */
	private record Dropped(ItemStack stack, long tick) {
	}

	private static final Map<UUID, List<Dropped>> DROPPED = new HashMap<>();
	private static final Map<UUID, Integer> WALLS = new HashMap<>();
	private static final Map<UUID, Integer> RIGS = new HashMap<>();
	private static final Map<UUID, Long> QUIET = new HashMap<>();
	private static final Map<UUID, int[]> RATTLE = new HashMap<>();
	/** What the post's list says has been built so far. */
	private static final List<String> LIST = new ArrayList<>();
	private static Acts acts;
	private static MobType nut;
	private static MobType curl;
	private static MobType assembly;

	/** One lot of parts that makes something when it is dropped together. */
	private record Spares(String name, String line, String result, int count, String... wants) {
	}

	public FallenOff() {
		super(Letter.F, 7, "Fallen Off", 0x8A7A62);
	}

	@Override
	public String subject() {
		return "one part fallen from a machine in E-7, part number not legible";
	}

	@Override
	public String subjectPlace() {
		return "fallenoff_the_part";
	}

	@Override
	public String thinPointPlace() {
		return "fallenoff_ring_hole";
	}

	@Override
	public String postPlace() {
		return "fallenoff_post";
	}

	@Override
	public String arrival() {
		return "Reading: loose. Something close by has just been tightened.";
	}

	@Override
	public List<String> biomes() {
		return List.of("nut_hills", "swarf_plains", "girder_yards", "oil_sumps");
	}

	@Override
	public List<String> rock() {
		return List.of("cc:fallenoff_scrap_plate", "cc:fallenoff_swarf", "cc:fallenoff_nut_heap");
	}

	@Override
	public String bossPlace() {
		return "fallenoff_assembly_floor";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Scrap(seed);
	}

	private static List<Spares> spares() {
		return List.of(
			new Spares("Tightener", "a spanner that fits, the first one", "fallenoff_tightener", 1,
				"pure_fallenoff_swarfstone", "3", "pure_fallenoff_cottertin", "3", "pure_fallenoff_stripgold", "2", "fallenoff_spare_part", "1", "minecraft:iron_ingot", "6"),
			new Spares("Rig", "a rig that digs, standing on one leg", "", 0, "minecraft:iron_nugget", "12", "minecraft:iron_ingot", "3", "minecraft:redstone", "2"),
			new Spares("Stove", "a stove in a wheel hub, still warm", "fallenoff_foremans_tea", 3, "minecraft:furnace", "1", "minecraft:iron_ingot", "4", "raw_fallenoff_washerite", "4"));
	}

	/**
	 * Parts lying on the ground close together are taken up once they have settled and made into whatever they add up to. Something
	 * small and unexplained now and then happens as well, but never while the place has gone quiet.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		UUID who = player.getUUID();
		pile(player, level);
		if (QUIET.getOrDefault(who, 0L) > level.getGameTime()) {
			return;
		}
		RandomSource random = level.getRandom();
		Vec3 here = player.position();
		if (random.nextInt(150) == 0) {
			person(player, level);
		} else if (random.nextInt(240) == 0) {
			wall(player, level);
		} else if (random.nextInt(300) == 0) {
			quarter(player, level);
		} else if (random.nextInt(40) == 0) {
			Acts.sound(level, here.add(random.nextGaussian() * 7, 0, random.nextGaussian() * 7), "block.chain.fall", 0.9, 0.8 + random.nextDouble() * 0.4);
			if (random.nextInt(5) == 0 && player.onGround()) {
				player.setDeltaMovement(player.getDeltaMovement().add((random.nextDouble() - 0.5) * 0.3, 0.15, (random.nextDouble() - 0.5) * 0.3));
			}
		}
	}

	private static void pile(ServerPlayer player, ServerLevel level) {
		List<ItemEntity> lying = level.getEntitiesOfClass(ItemEntity.class, player.getBoundingBox().inflate(8, 3, 8),
			each -> each.isAlive() && each.onGround() && each.getAge() >= 30 && !each.entityTags().contains(USED));
		if (lying.isEmpty()) {
			return;
		}
		Map<String, Integer> have = new HashMap<>();
		List<Dropped> memory = DROPPED.computeIfAbsent(player.getUUID(), key -> new ArrayList<>());
		for (ItemEntity each : lying) {
			ItemStack stack = each.getItem();
			String id = CustomItems.idOf(stack);
			if (id != null) {
				have.merge(id, stack.getCount(), Integer::sum);
			}
			if (!each.entityTags().contains(SEEN)) {
				each.addTag(SEEN);
				if (memory.size() < 12) {
					memory.add(new Dropped(stack.copyWithCount(1), level.getGameTime()));
				}
			}
		}
		for (Spares lot : spares()) {
			if (!enough(have, lot) || lot.result().isEmpty() && RIGS.getOrDefault(player.getUUID(), 0) >= 2) {
				continue;
			}
			Vec3 at = lying.getFirst().position();
			for (int i = 0; i < lot.wants().length; i += 2) {
				take(lying, lot.wants()[i], Integer.parseInt(lot.wants()[i + 1]));
			}
			for (int i = 0; i < 5; i++) {
				int n = i;
				Tasks.later(n * 6, () -> {
					Sfx.burst(level, at.add(0, 0.4, 0), ParticleTypes.CRIT, 6, 0.3);
					Acts.sound(level, at, n % 2 == 0 ? "block.chain.place" : "block.iron_trapdoor.close", 1.0, 0.7 + n * 0.1);
				});
			}
			Tasks.later(34, () -> finish(player, level, at, lot));
			return;
		}
	}

	private static boolean enough(Map<String, Integer> have, Spares lot) {
		for (int i = 0; i < lot.wants().length; i += 2) {
			if (have.getOrDefault(lot.wants()[i], 0) < Integer.parseInt(lot.wants()[i + 1])) {
				return false;
			}
		}
		return true;
	}

	private static void take(List<ItemEntity> lying, String id, int count) {
		int left = count;
		for (ItemEntity each : lying) {
			if (left <= 0) {
				return;
			}
			ItemStack stack = each.getItem();
			if (each.isAlive() && id.equals(CustomItems.idOf(stack))) {
				int took = Math.min(left, stack.getCount());
				left -= took;
				if (took >= stack.getCount()) {
					each.discard();
				} else {
					each.setItem(stack.copyWithCount(stack.getCount() - took));
				}
			}
		}
	}

	private static void finish(ServerPlayer player, ServerLevel level, Vec3 at, Spares lot) {
		LIST.add(lot.line());
		int number = LIST.size();
		Sfx.burst(level, at.add(0, 0.6, 0), ParticleTypes.ELECTRIC_SPARK, 20, 0.4);
		Acts.sound(level, at, "block.anvil.place", 1.2, 0.9);
		if (lot.result().isEmpty()) {
			rig(player, level, at);
		} else {
			drop(level, at.add(0, 0.5, 0), lot.result(), lot.count());
		}
		Txt.send(player, "&7Post list, line " + number + ": " + lot.line() + ". Line " + (number + 1) + " is blank.");
	}

	private static void drop(ServerLevel level, Vec3 at, String id, int count) {
		ItemEntity thing = new ItemEntity(level, at.x, at.y, at.z, CustomItems.stack(id, count));
		thing.addTag(USED);
		thing.addTag(SEEN);
		thing.setDeltaMovement(level.getRandom().nextGaussian() * 0.05, 0.25, level.getRandom().nextGaussian() * 0.05);
		level.addFreshEntity(thing);
	}

	/** A frame of loose parts that digs for a while and then comes apart where it stands. */
	private static void rig(ServerPlayer player, ServerLevel level, Vec3 at) {
		UUID who = player.getUUID();
		BlockPos base = BlockPos.containing(at);
		BlockState iron = Blk.of("iron_block");
		int[][] spots = {{0, 0, 0}, {0, 1, 0}, {0, 2, 0}, {0, 3, 0}, {0, 4, 0}, {1, 1, 0}, {-1, 1, 0}};
		BlockState[] kinds = {iron, Blk.of("piston[facing=up]"), Blk.of("iron_chain[axis=y]"), Blk.of("iron_chain[axis=y]"), Blk.of("anvil[facing=east]"),
			Blk.of("iron_chain[axis=x]"), Blk.of("iron_chain[axis=x]")};
		List<BlockPos> placed = new ArrayList<>();
		List<BlockState> states = new ArrayList<>();
		for (int i = 0; i < spots.length; i++) {
			BlockPos pos = base.offset(spots[i][0], spots[i][1], spots[i][2]);
			if (level.getBlockState(pos).isAir()) {
				level.setBlock(pos, kinds[i], 3);
				placed.add(pos);
				states.add(kinds[i]);
			}
		}
		RIGS.merge(who, 1, Integer::sum);
		int[] runs = {0};
		Tasks.Handle[] handle = new Tasks.Handle[1];
		handle[0] = Tasks.every(40, () -> {
			runs[0]++;
			if (runs[0] > 11 || level.getBlockState(base) != iron) {
				for (int i = 0; i < placed.size(); i++) {
					if (level.getBlockState(placed.get(i)) == states.get(i)) {
						level.setBlock(placed.get(i), Blk.of("air"), 3);
					}
				}
				Vec3 top = at.add(0, 2, 0);
				Sfx.burst(level, top, ParticleTypes.CLOUD, 24, 0.4);
				Acts.sound(level, top, "block.chain.break", 1.4, 0.6);
				Acts.sound(level, top, "block.anvil.land", 1.0, 0.6);
				RIGS.merge(who, -1, Integer::sum);
				handle[0].cancel();
				return;
			}
			Acts.sound(level, at, runs[0] % 2 == 0 ? "block.piston.extend" : "block.piston.contract", 0.9, 0.8);
			Sfx.burst(level, at.add(0, 5, 0), ParticleTypes.SMOKE, 4, 0.05);
			double roll = level.getRandom().nextDouble();
			String found = roll < 0.5 ? "raw_fallenoff_washerite" : roll < 0.8 ? "raw_fallenoff_swarfstone" : roll < 0.95 ? "raw_fallenoff_cottertin" : "raw_fallenoff_stripgold";
			drop(level, at.add(0, 1.4, 0), found, 1 + level.getRandom().nextInt(2));
		});
	}

	/** Parts lay themselves out flat on the ground in the shape of a person, stand up, and fall down. */
	private static void person(ServerPlayer player, ServerLevel level) {
		Vec3 look = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
		int cx = (int) Math.floor(player.getX() + look.x * 13), cz = (int) Math.floor(player.getZ() + look.z * 13);
		int ground = level.getHeight(Heightmap.Types.WORLD_SURFACE, cx, cz);
		int[][] flat = {{0, -4}, {0, -3}, {0, -2}, {0, -1}, {0, 0}, {-1, -3}, {-2, -3}, {1, -3}, {2, -3}, {-1, 1}, {-1, 2}, {-1, 3}, {-1, 4}, {1, 1}, {1, 2}, {1, 3}, {1, 4}};
		Map<BlockPos, BlockState> laid = new HashMap<>();
		BlockState plate = Blk.of("cc:fallenoff_scrap_plate"), nuts = Blk.of("cc:fallenoff_nut_heap"), head = Blk.of("grindstone[face=floor,facing=east]");
		for (int i = 0; i < flat.length; i++) {
			put(level, laid, new BlockPos(cx + flat[i][0], ground, cz + flat[i][1]), i == 0 ? head : i % 3 == 0 ? nuts : plate);
		}
		Acts.sound(level, new Vec3(cx, ground, cz), "block.chain.fall", 1.4, 0.7);
		Tasks.later(30, () -> {
			clear(level, laid);
			for (int i = 0; i < flat.length; i++) {
				put(level, laid, new BlockPos(cx + flat[i][0], ground + 4 - flat[i][1], cz), i == 0 ? head : i % 3 == 0 ? nuts : plate);
			}
			Acts.sound(level, new Vec3(cx, ground + 4, cz), "block.anvil.place", 1.2, 0.6);
			Acts.sound(level, new Vec3(cx, ground + 4, cz), "entity.iron_golem.step", 1.4, 0.6);
		});
		Tasks.later(80, () -> {
			clear(level, laid);
			Vec3 middle = new Vec3(cx + 0.5, ground + 3, cz + 0.5);
			Sfx.burst(level, middle, ParticleTypes.CLOUD, 30, 0.5);
			Acts.sound(level, middle, "block.anvil.land", 1.6, 0.5);
			Acts.sound(level, middle, "block.chain.break", 1.4, 0.8);
			for (int i = 0; i < 4; i++) {
				BlockPos spot = new BlockPos(cx + level.getRandom().nextInt(5) - 2, ground, cz + level.getRandom().nextInt(5) - 2);
				if (level.getBlockState(spot).isAir()) {
					level.setBlock(spot, nuts, 3);
				}
			}
		});
	}

	private static void put(ServerLevel level, Map<BlockPos, BlockState> laid, BlockPos pos, BlockState state) {
		if (level.getBlockState(pos).isAir()) {
			level.setBlock(pos, state, 3);
			laid.put(pos, state);
		}
	}

	private static void clear(ServerLevel level, Map<BlockPos, BlockState> laid) {
		laid.forEach((pos, state) -> {
			if (level.getBlockState(pos) == state) {
				level.setBlock(pos, Blk.of("air"), 3);
			}
		});
		laid.clear();
	}

	/** Something dropped on an earlier visit has been built into a wall that was not there. It sits behind glass. */
	private static void wall(ServerPlayer player, ServerLevel level) {
		UUID who = player.getUUID();
		List<Dropped> memory = DROPPED.get(who);
		if (memory == null || WALLS.getOrDefault(who, 0) >= 4) {
			return;
		}
		Dropped pick = null;
		for (Dropped each : memory) {
			if (level.getGameTime() - each.tick() > 2400) {
				pick = each;
				break;
			}
		}
		if (pick == null) {
			return;
		}
		memory.remove(pick);
		WALLS.merge(who, 1, Integer::sum);
		Vec3 look = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
		boolean alongX = Math.abs(look.x) > Math.abs(look.z);
		int nx = alongX ? (look.x > 0 ? -1 : 1) : 0, nz = alongX ? 0 : (look.z > 0 ? -1 : 1);
		int cx = (int) Math.floor(player.getX() - look.x * 16), cz = (int) Math.floor(player.getZ() - look.z * 16);
		int ground = level.getHeight(Heightmap.Types.WORLD_SURFACE, cx, cz);
		BlockState plate = Blk.of("cc:fallenoff_scrap_plate"), nuts = Blk.of("cc:fallenoff_nut_heap"), iron = Blk.of("iron_block");
		for (int i = -3; i <= 3; i++) {
			for (int h = -1; h <= 3; h++) {
				for (int depth = 0; depth < 2; depth++) {
					int x = cx + (alongX ? depth * nx : i), z = cz + (alongX ? i : depth * nz);
					BlockPos pos = new BlockPos(x, ground + h, z);
					boolean pocket = i == 0 && h == 1;
					BlockState state = pocket ? (depth == 0 ? Blk.of("glass") : Blk.of("air")) : level.getRandom().nextInt(5) == 0 ? nuts : level.getRandom().nextInt(7) == 0 ? iron : plate;
					BlockState here = level.getBlockState(pos);
					if (pocket || here.isAir() || here.canBeReplaced()) {
						level.setBlock(pos, state, 3);
					}
				}
			}
		}
		BlockPos inside = new BlockPos(cx, ground + 1, cz);
		ItemEntity thing = new ItemEntity(level, inside.getX() + 0.5, inside.getY() + 0.1, inside.getZ() + 0.5, pick.stack());
		thing.setDeltaMovement(Vec3.ZERO);
		thing.setUnlimitedLifetime();
		thing.addTag(USED);
		thing.addTag(SEEN);
		level.addFreshEntity(thing);
	}

	/** It goes quiet. Then every loose part within sight that can be turned is turned a quarter, like a nut being tightened. */
	private static void quarter(ServerPlayer player, ServerLevel level) {
		QUIET.put(player.getUUID(), level.getGameTime() + 140);
		Tasks.later(80, () -> {
			BlockPos from = player.blockPosition();
			int turned = 0;
			for (int dx = -16; dx <= 16; dx++) {
				for (int dy = -8; dy <= 8; dy++) {
					for (int dz = -16; dz <= 16; dz++) {
						BlockPos pos = from.offset(dx, dy, dz);
						BlockState state = level.getBlockState(pos);
						if (!state.isAir() && TURNS.contains(BuiltInRegistries.BLOCK.getKey(state.getBlock()).getPath())) {
							BlockState turn = state.rotate(Rotation.CLOCKWISE_90);
							if (turn != state) {
								level.setBlock(pos, turn, 2);
								turned++;
							}
						}
					}
				}
			}
			if (turned > 0) {
				Acts.sound(level, player.position(), "block.grindstone.use", 1.0, 0.5);
				Acts.sound(level, player.position().add(0, 1, 0), "block.chain.place", 1.2, 0.6);
			}
		});
	}

	/**
	 * Four kinds of ground in cells about 210 blocks across. Nut hills are heaped high and holed through. Swarf plains are low and
	 * curled in ridges. Girder yards are stepped plates with a seam every twelve blocks, and things half built stand on them. Sumps
	 * are low, greasy and full of black water.
	 */
	private static final class Scrap extends Land {
		private static final int BASE = 78;
		private static final int WATER = 68;
		private final BlockState plate = b("cc:fallenoff_scrap_plate"), swarf = b("cc:fallenoff_swarf"), nuts = b("cc:fallenoff_nut_heap"), grease = b("cc:fallenoff_sump_grease"),
			bed = b("bedrock"), water = b("water"), air = b("air"), girder = b("polished_basalt[axis=y]"), brace = b("iron_chain[axis=y]"), piston = b("piston[facing=up]"),
			anvil = b("anvil[facing=east]"), stone = b("grindstone[face=floor,facing=east]"), drum = b("barrel[facing=up]"), iron = b("iron_block"), lamp = b("lantern");

		Scrap(long seed) {
			super(seed);
		}

		@Override
		public int seaLevel() {
			return WATER + 1;
		}

		private double height(int kind, int x, int z) {
			return switch (kind) {
				case 0 -> BASE + 12 + 62 * Math.pow(Math.max(0, 0.5 + 0.5 * Noise.layers(seed ^ 11, x, z, 110, 3)), 1.5) + 2.5 * Noise.at(seed ^ 12, x, z, 8);
				case 1 -> BASE + 2 + 6 * Noise.ridge(seed ^ 21, x, z, 14) + 3 * Noise.at(seed ^ 22, x, z, 50);
				case 2 -> BASE + 4 * Math.floor(2.5 + 2.2 * Noise.layers(seed ^ 31, x, z, 85, 2));
				default -> BASE - 16 + 14 * (0.5 + 0.5 * Noise.layers(seed ^ 41, x, z, 60, 3));
			};
		}

		private int top(int x, int z) {
			Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 210);
			int kind = (int) (cell.roll(1) * 4);
			return (int) Math.round(Noise.mix(BASE, height(kind, x, z), Noise.step(2, 46, cell.edge())));
		}

		@Override
		public int surface(int x, int z) {
			return top(x, z);
		}

		@Override
		public int biome(int x, int z) {
			return (int) (Noise.cell(seed ^ 1, x, z, 210).roll(1) * 4);
		}

		@Override
		public void column(Column c) {
			int kind = biome(c.x, c.z), top = top(c.x, c.z);
			c.set(c.minY, bed);
			c.fill(c.minY + 1, top, plate);
			for (int y = c.minY + 2; y < top - 3; y++) {
				int s = Math.floorMod(y * 3 + (int) (c.x * 0.2 + c.z * 0.15), 17);
				if (s < 2) {
					c.set(y, nuts);
				} else if (s == 5) {
					c.set(y, swarf);
				}
			}
			switch (kind) {
				case 0 -> {
					for (int y = BASE - 24; y < top - 8; y += 4) {
						if (Math.abs(Noise.at(seed ^ 51, c.x, y, c.z, 30)) < 0.07 && Math.abs(Noise.at(seed ^ 52, c.x, y, c.z, 30)) < 0.07) {
							c.fill(y, y + 3, air);
						}
					}
					c.fill(top - 3, top, nuts);
					if (Noise.at(seed ^ 13, c.x, c.z, 7) > 0.5) {
						c.set(top, plate);
					}
				}
				case 1 -> {
					c.fill(top - 3, top, swarf);
					if (Noise.at(seed ^ 23, c.x, c.z, 9) > 0.62) {
						c.set(top, plate);
					}
				}
				case 2 -> {
					c.fill(top - 1, top, plate);
					if (Math.floorMod(c.x, 12) == 0 || Math.floorMod(c.z, 12) == 0) {
						c.set(top, grease);
					}
				}
				default -> {
					c.fill(top - 2, top, grease);
					if (top < WATER) {
						c.fill(top + 1, WATER, water);
					}
				}
			}
		}

		@Override
		public void dress(Dresser d) {
			// Nut hills: heaps of nuts, washers as wide as a house, wheels half way onto an axle and stacks of pistons.
			d.scatter(1.4, 0, (x, y, z) -> d.blob(x, y + 1, z, d.range(3.0, 6.0), d.range(2.0, 4.0), d.range(3.0, 6.0), 0.4, false, nuts));
			d.scatter(0.8, 0, (x, y, z) -> {
				double r = d.range(2.5, 5.0);
				d.disc(x, y, z, r, false, plate);
				d.disc(x, y, z, 1.0, false, air);
			});
			d.scatter(0.35, 0, (x, y, z) -> d.arch(x, y, z, d.range(0.0, Math.PI), d.range(8.0, 14.0), d.range(6.0, 10.0), 1.0, girder));
			d.scatter(0.3, 0, (x, y, z) -> d.post(x, y, z, d.range(4, 9), piston));
			// Swarf plains: curls, loose washers and a grindstone now and then.
			d.scatter(0.9, 1, (x, y, z) -> d.arch(x, y, z, d.range(0.0, Math.PI), d.range(5.0, 9.0), d.range(3.0, 6.0), 0.8, swarf));
			d.scatter(0.8, 1, (x, y, z) -> d.blob(x, y, z, d.range(3.0, 5.0), 1.4, d.range(3.0, 5.0), 0.3, false, swarf));
			d.scatter(0.6, 1, (x, y, z) -> {
				d.disc(x, y, z, d.range(1.6, 2.6), false, plate);
				d.set(x, y, z, air);
			});
			d.scatter(0.2, 1, (x, y, z) -> d.set(x, y, z, stone));
			// Girder yards: frames that stop part way, a crane that has got as far as its jib, wheels and anvils.
			d.scatter(0.55, 2, (x, y, z) -> {
				int h = d.range(9, 15), w = d.range(4, 8);
				d.post(x, y, z, h, girder);
				d.post(x + w, y, z, h, girder);
				d.beam(x, y + h - 1, z, x + w, y + h - 1, z, 0.5, 0.5, girder);
				d.beam(x, y + 1, z, x + w, y + h - 2, z, 0.5, 0.5, brace);
			});
			d.scatter(0.25, 2, (x, y, z) -> {
				int h = d.range(14, 20);
				d.post(x, y, z, h, girder);
				d.beam(x, y + h, z, x + d.range(8, 12), y + h - 3, z + d.range(-3, 3), 0.5, 0.5, girder);
				d.set(x, y + h + 1, z, lamp);
			});
			d.scatter(0.5, 2, (x, y, z) -> d.set(x, y, z, anvil));
			d.scatter(0.4, 2, (x, y, z) -> d.arch(x, y, z, d.range(0.0, Math.PI), d.range(6.0, 10.0), d.range(5.0, 8.0), 1.0, brace));
			// Sumps: oil drums, humps of grease and a pipe that goes nowhere.
			d.scatter(0.9, 3, (x, y, z) -> d.post(x, y, z, 2, drum));
			d.scatter(0.6, 3, (x, y, z) -> d.blob(x, y, z, d.range(2.0, 4.0), 1.4, d.range(2.0, 4.0), 0.3, false, grease));
			d.scatter(0.3, 3, (x, y, z) -> d.beam(x, y + 3, z, x + d.range(6, 10), y + 3, z + d.range(-4, 4), 0.5, 0.5, iron));
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("fallenoff_scrap_plate", "Scrap Plate", 1.6, 0, "Cut off something bigger. The bolt holes are still in it and they are all in the wrong places.");
		kit.block("fallenoff_swarf", "Swarf", 0.8, 0, "Shavings off a lathe, curled. They were left running and nobody came.");
		kit.block("fallenoff_nut_heap", "Nut Heap", 1.0, 0, "Nuts in a drift. Every one is loose by a quarter turn.");
		kit.block("fallenoff_sump_grease", "Sump Grease", 0.6, 0, "Black and warm. It comes up in your hand and it does not come off.");
		kit.ore("fallenoff_washerite", "Washerite", 0, -20, 140, 0, Items.IRON_NUGGET, "Flat rings with nothing to go round. They sit in the rock in stacks of two.");
		kit.ore("fallenoff_swarfstone", "Swarfstone", 1, -40, 120, 0, Items.COPPER_INGOT, "Shavings pressed so hard they set. It is sharp on every side.");
		kit.ore("fallenoff_cottertin", "Cotter Tin", 2, -64, 60, 2, Items.IRON_INGOT, "A pin bent back on itself. Pull one and the whole seam lets go.");
		kit.ore("fallenoff_stripgold", "Stripgold", 3, -64, 10, 4, Items.GOLD_INGOT, "Gold that was a thread once. It has been turned past its limit and now it only spins.");
		kit.part("fallenoff_spare_part", "Part Number Illegible", Items.IRON_NUGGET, "Stamped steel with the number worn smooth. It will fit something. It will not say what.");

		kit.armour("fallenoff_mismatch", "Mismatch", new String[] {"Hubcap Helm", "Crankback Mail", "Wire Cuisses", "Odd Boots"}, 0x8A8E96, 1.0,
				"Washers threaded on wire for mail. A gear for one shoulder only. A bolt through every edge and half the nuts missing. A crank handle out of the back.", STRENGTH, 30, SPEED, 20)
			.two("Loose Fit. +30 Strength and +20 Speed.", STRENGTH, 30, SPEED, 20)
			.four("Rattle: every hit you take shakes a washer loose. Each gives 14 Strength and 8 Speed for eight seconds, up to six. The sixth sheds the lot: everything within six blocks is cut for 320 and thrown off.", DEFENSE, 40)
			.always(player -> {
				int[] rattle = RATTLE.get(player.getUUID());
				if (rattle == null) {
					return;
				}
				if (Tasks.tick() - rattle[1] > 160) {
					rattle[0] = 0;
				} else if (rattle[0] > 0 && Gear.setForm(player, "fallenoff_mismatch") > 0) {
					act.buff(player, "fallenoff_rattle", 2, STRENGTH, 14 * rattle[0], SPEED, 8 * rattle[0]);
				}
			})
			.on(1, Kit.onHurt("Rattle", 0.5, "With the whole set worn every hit shakes a washer loose, to six. Each is 14 Strength and 8 Speed for eight seconds. The sixth sheds everything: whatever is within six blocks is cut for 320 and thrown off.", (player, attacker) -> {
				if (Gear.setForm(player, "fallenoff_mismatch") <= 0) {
					return;
				}
				int[] rattle = RATTLE.computeIfAbsent(player.getUUID(), key -> new int[2]);
				if (Tasks.tick() - rattle[1] > 160) {
					rattle[0] = 0;
				}
				rattle[1] = (int) Tasks.tick();
				rattle[0]++;
				Acts.sound(player, "block.chain.hit", 1.0, 0.8 + rattle[0] * 0.1);
				if (rattle[0] >= 6) {
					rattle[0] = 0;
					Vec3 at = player.position();
					Gear.nearby(player.level(), at, 6, Gear.enemies(player)).forEach(each -> {
						act.strike(player, each, 320);
						if (!Gear.resistsControl(each)) {
							Vec3 away = each.position().subtract(at).normalize();
							each.setDeltaMovement(away.x * 1.3, 0.4, away.z * 1.3);
							each.needsSync = true;
						}
					});
					Sfx.circle(player.level(), at.add(0, 0.4, 0), 6, ParticleTypes.CRIT, 48);
					Acts.sound(player, "block.chain.break", 1.4, 0.7);
				}
			})).winged().make();

		kit.gear("fallenoff_tightener", "Tightener", ItemKind.SWORD, true, "Adjustable. It has been adjusted by everyone and it now fits what it is on.",
			List.of(Kit.click("Take Up the Slack", 60, 10, "Everything within six blocks is dragged to a spot three blocks ahead of you and cut for 230. A half second later it is squeezed for 200 and slowed for three seconds.", player -> {
				ServerLevel level = player.level();
				Vec3 to = player.position().add(com.civilcraft.slayer.Kit.flat(player.getLookAngle()).scale(3));
				List<LivingEntity> in = Gear.nearby(level, player.position(), 6, Gear.enemies(player));
				in.forEach(each -> {
					act.strike(player, each, 230);
					if (!Gear.resistsControl(each)) {
						Vec3 way = to.subtract(each.position());
						each.setDeltaMovement(way.x * 0.35, 0.2, way.z * 0.35);
						each.needsSync = true;
					}
				});
				Tasks.later(10, () -> in.forEach(each -> {
					if (each.isAlive()) {
						act.strike(player, each, 200);
						Acts.effect(each, MobEffects.SLOWNESS, 3, 2);
					}
				}));
				Sfx.circle(level, to.add(0, 0.4, 0), 3, ParticleTypes.CRIT, 30);
				Acts.sound(player, "block.grindstone.use", 1.2, 0.7);
			})), DAMAGE, 205, STRENGTH, 85, CRIT_DAMAGE, 40, DEFENSE, 20);
		kit.gear("fallenoff_cotter_pin", "Cotter Pin", ItemKind.DAGGER, false, "A pin that holds a wheel on. Spread, it holds nothing and it is very good at that.",
			List.of(Kit.click("Both Legs", 40, 8, "The nearest enemy within four blocks is cut twice for 150, once for each leg of the pin. You are set down two blocks behind it.", player -> {
				ServerLevel level = player.level();
				List<LivingEntity> near = Gear.nearby(level, player.position(), 4, Gear.enemies(player));
				LivingEntity target = near.stream().min(Comparator.comparingDouble(each -> each.distanceToSqr(player))).orElse(null);
				if (target == null) {
					return;
				}
				act.strike(player, target, 150);
				Tasks.later(6, () -> {
					if (target.isAlive()) {
						act.strike(player, target, 150);
					}
				});
				Vec3 behind = target.position().add(target.position().subtract(player.position()).normalize().scale(2));
				player.teleportTo(behind.x, target.getY(), behind.z);
				Sfx.burst(level, target.position().add(0, 1, 0), ParticleTypes.CRIT, 14, 0.4);
				Acts.sound(player, "entity.player.attack.sweep", 1.2, 1.4);
			})), DAMAGE, 150, STRENGTH, 70, CRIT_CHANCE, 25, CRIT_DAMAGE, 55, SPEED, 12);
		kit.gear("fallenoff_plumb_line", "Plumb Line", ItemKind.SPEAR, false, "A weight on a pole. It is the only thing in the copy that knows which way is down.",
			List.of(Kit.click("Drop the Bob", 55, 9, "A line twelve blocks long goes down ahead of you. Everything on it is cut for 260 and pinned to the ground for two seconds.", player -> {
				act.lance(player, 0xC9A24A, 12, 1.6, 260).forEach(each -> {
					Acts.effect(each, MobEffects.SLOWNESS, 2, 4);
					if (!Gear.resistsControl(each)) {
						each.setDeltaMovement(0, -0.8, 0);
						each.needsSync = true;
					}
				});
				Acts.sound(player, "block.chain.fall", 1.4, 0.8);
			})), DAMAGE, 178, STRENGTH, 85, SPEED, 10);
		kit.gear("fallenoff_flywheel_axe", "Flywheel Axe", ItemKind.AXE, false, "A wheel with two bits on it. It takes a long time to start and a longer time to stop.",
			List.of(Kit.click("Spin Up", 65, 11, "Three cuts round you, a half second apart, at three four and five blocks. They are 130 160 and 200.", player -> {
				double[] damage = {130, 160, 200};
				for (int i = 0; i < 3; i++) {
					int n = i;
					Tasks.later(n * 10, () -> {
						ServerLevel level = player.level();
						Vec3 at = player.position();
						Gear.nearby(level, at, 3 + n, Gear.enemies(player)).forEach(each -> act.strike(player, each, damage[n]));
						Sfx.circle(level, at.add(0, 0.5, 0), 3 + n, ParticleTypes.CRIT, 36);
						Acts.sound(player, "entity.iron_golem.attack", 1.0, 0.7 + n * 0.2);
					});
				}
			})), DAMAGE, 215, STRENGTH, 95, DEFENSE, 15);
		kit.gear("fallenoff_jack", "Bottle Jack", ItemKind.STAFF, false, "Lifts a car with four pumps. Nobody here has a car to lift.",
			List.of(Kit.click("Jack Up", 70, 13, "Everything within three and a half blocks of the spot you look at is lifted three blocks and cut for 150. It comes down a second later for 150 more.", player -> {
				ServerLevel level = player.level();
				Vec3 at = Acts.aim(player, 16);
				List<LivingEntity> in = Gear.nearby(level, at, 3.5, Gear.enemies(player));
				in.forEach(each -> {
					act.strike(player, each, 150);
					if (!Gear.resistsControl(each)) {
						each.setDeltaMovement(0, 1.0, 0);
						each.needsSync = true;
					}
				});
				Tasks.later(24, () -> in.forEach(each -> {
					if (each.isAlive()) {
						act.strike(player, each, 150);
						each.setDeltaMovement(0, -1.2, 0);
						each.needsSync = true;
					}
				}));
				Sfx.circle(level, at.add(0, 0.4, 0), 3.5, ParticleTypes.ELECTRIC_SPARK, 30);
				Acts.sound(level, at, "block.piston.extend", 1.4, 0.6);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "fallenoff_pry_pick", "Pry Pick", "A crowbar with a point. The rock was not holding on anyway.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "fallenoff_wedge_axe", "Wedge Axe", "A splitting wedge on a handle. It goes in once and stays.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "fallenoff_dustpan", "Dustpan", "Flat, wide and square. It has never been given a brush.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "fallenoff_swarf_rake", "Swarf Rake", "Tines of bent wire. It leaves the rows in curls.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "fallenoff_magnet_rod", "Magnet Rod", "A horseshoe on a cord. What bites was already in the water and made of iron.", null, INTELLIGENCE, 20);

		kit.charm("fallenoff_spare_nut", "Spare Nut", Items.IRON_NUGGET, "It came in a bag of them. Not one of the others has been found.",
			"While you stand still you have 80 more Defense.", player -> {
				if (player.onGround() && player.getDeltaMovement().horizontalDistanceSqr() < 0.0006) {
					act.buff(player, "fallenoff_spare_nut", 1, DEFENSE, 80);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("fallenoff_odd_washer", "One Odd Washer", Items.CLOCK, "It is the wrong size for everything. That is how it ended up in your pocket.",
			"Above half health you have 40 more Speed. Below it you have 90 more Defense.", player -> {
				if (Vitals.hp(player) > Vitals.maxHp(player) * 0.5) {
					act.buff(player, "fallenoff_odd_washer_fast", 1, SPEED, 40);
				} else {
					act.buff(player, "fallenoff_odd_washer_hard", 1, DEFENSE, 90);
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("fallenoff_cob_loaf", "Cob Loaf", Items.BREAD, "Cut at ten and eaten at eleven by somebody with oil to the elbow.", "Eat",
			"Heals 30% of your health and gives 50 more Strength for 20 seconds.", 25, player -> {
				Acts.heal(player, 0.3);
				act.buff(player, "fallenoff_cob_loaf", 20, STRENGTH, 50);
			}, "minecraft:bread", 1, "minecraft:iron_nugget", 2);
		kit.food("fallenoff_foremans_tea", "Foreman's Tea", Items.HONEY_BOTTLE, "Stewed. It was hot when it was poured and it has been hot ever since.", "Drink",
			"Heals 10% of your health and gives 70 more Speed and 40 more Defense for 30 seconds.", 40, player -> {
				Acts.heal(player, 0.1);
				act.buff(player, "fallenoff_foremans_tea", 30, SPEED, 70, DEFENSE, 40);
			}, "minecraft:glass_bottle", 1, "minecraft:iron_ingot", 1);
		kit.odd("fallenoff_spanner", "Open Spanner", Items.STICK, "One end is open and the other end is open. It turns nothing and that has never stopped it.",
			Kit.click("Quarter Turn", 50, 24, "Everything within seven blocks is swung a quarter turn round you, held for two seconds and cut for 110.", player -> {
				ServerLevel level = player.level();
				Vec3 at = player.position();
				Gear.nearby(level, at, 7, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 110);
					Acts.effect(each, MobEffects.SLOWNESS, 2, 4);
					Vec3 off = each.position().subtract(at);
					double dx = -off.z - off.x, dz = off.x - off.z;
					if (!Gear.resistsControl(each) && level.noCollision(each, each.getBoundingBox().move(dx, 0, dz))) {
						each.teleportTo(each.getX() + dx, each.getY(), each.getZ() + dz);
						each.needsSync = true;
					}
				});
				Sfx.circle(level, at.add(0, 0.4, 0), 7, ParticleTypes.CRIT, 48);
				Acts.sound(player, "block.grindstone.use", 1.2, 0.6);
			}));
		// The post's own book: found there and never made, so it takes no recipe of its own away from the spanner.
		com.civilcraft.items.CustomItem.of("fallenoff_ledger", "Post Ledger", ItemKind.CONSUMABLE, com.civilcraft.items.Rarity.UNCOMMON)
			.look(com.civilcraft.items.Look.of(Items.BOOK).model("fallenoff_ledger")).lore("&7Ruled in pencil. The last line is always empty, however many have been written.")
			.stack(1).source(com.civilcraft.items.Source.EVENT).sell(12).ability(
			Kit.click("Read the List", 0, 2, "Reads out what the post has had built so far, with a blank line at the end.", player -> {
				Txt.send(player, "&7Post list.");
				for (int i = 0; i < LIST.size(); i++) {
					Txt.send(player, "&7" + (i + 1) + ". " + LIST.get(i));
				}
				Txt.send(player, "&7" + (LIST.size() + 1) + ". ");
				Acts.sound(player, "block.lever.click", 0.6, 1.4);
			})).register();
		com.civilcraft.items.ItemTags.file("Copy " + label + " | " + name + ", the post", "fallenoff_ledger");

		creatures(kit);
		site("fallenoff_spares_yard", "The Spares Yard", 4, "fallenoff_nut", "fallenoff_nut", "fallenoff_curl");
		site("fallenoff_half_crane", "The Half Crane", 3, "fallenoff_curl", "fallenoff_curl", "fallenoff_nut");
		kit.loot("fallenoff_spares_yard", Loot.drop("minecraft:iron_ingot", 3, 9, 0.8), Loot.drop("fallenoff_cob_loaf", 1, 3, 0.6), Loot.rare("fallenoff_spare_nut", 0.02));
		kit.loot("fallenoff_half_crane", Loot.drop("minecraft:iron_nugget", 6, 18, 0.8), Loot.drop("fallenoff_foremans_tea", 1, 2, 0.5), Loot.rare("fallenoff_odd_washer", 0.02));
		kit.loot("fallenoff_assembly_floor", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("fallenoff_foremans_tea", 2, 4, 0.8));
		kit.loot("fallenoff_the_part", Loot.drop("fallenoff_ledger", 1, 1, 1.0), Loot.drop("fallenoff_cob_loaf", 2, 4, 0.8));
		// What lies at the end of a climb: in the strongbox under the end of the spanner.
		kit.loot("fallenoff_high", Loot.drop("minecraft:gold_ingot", 3, 9, 0.8), Loot.drop("fallenoff_foremans_tea", 2, 4, 0.9), Loot.drop("raw_fallenoff_cottertin", 2, 5, 0.8), Loot.drop("raw_fallenoff_stripgold", 1, 3, 0.5),
			Loot.rare("fallenoff_spare_nut", 0.06), Loot.rare("fallenoff_odd_washer", 0.06));
		kit.loot("fallenoff_ring_hole", Loot.drop("minecraft:iron_ingot", 3, 8, 0.7));
		kit.loot("fallenoff_post", Loot.drop("fallenoff_cob_loaf", 2, 4, 0.8), Loot.drop("fallenoff_foremans_tea", 1, 3, 0.7));
	}

	/** How close a point is to the line between two others. */
	private static double offLine(Vec3 from, Vec3 to, Vec3 point) {
		Vec3 line = to.subtract(from);
		double length = line.lengthSqr();
		double along = length < 1.0E-6 ? 0 : Math.clamp(point.subtract(from).dot(line) / length, 0, 1);
		return from.add(line.scale(along)).distanceTo(point);
	}

	private void creatures(Kit kit) {
		nut = kit.creature(MobType.define("fallenoff_nut", EntityTypes.ZOMBIE).name("Loose Nut").hp(24).speed(0.85).every(90, mob -> {
			// It threads itself onto you. Anyone within six blocks is slowed for three seconds and a thread of sparks joins the two.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 36) {
				Sfx.line((ServerLevel) mob.level(), mob.position().add(0, 1, 0), player.position().add(0, 1, 0), ParticleTypes.ELECTRIC_SPARK, 0.5);
				Acts.effect(player, MobEffects.SLOWNESS, 3, 1);
				Acts.sound(mob, "block.chain.place", 1.0, 0.8);
			}
		}), Look.suit("fallenoff_nut").withHead());
		curl = kit.creature(MobType.define("fallenoff_curl", EntityTypes.ZOMBIE).name("Swarf Curl").hp(22).speed(1.1).every(70, mob -> {
			// It marks a straight line to where you stand and unwinds along it. Step off the line.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 9 && player.distanceToSqr(mob) < 144) {
				Vec3 from = mob.position(), to = player.position();
				Telegraph.line((ServerLevel) mob.level(), from, to, 1.6, 28, 0xC8CCD4).onFire(() -> {
					if (player.isAlive() && offLine(from, to, player.position()) <= 1.6) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.07).knockback(0));
					}
				});
				Acts.sound(mob, "block.chain.fall", 1.1, 1.4);
			}
		}), Look.suit("fallenoff_curl").withHead());
		MobType wrecker = kit.creature(MobType.define("fallenoff_wrecker", EntityTypes.VINDICATOR).name("Wrecker").hp(46).speed(1.0).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:iron_axe").every(80, mob -> {
				// It swings the bar in a wide arc and marks the arc first. Walk round behind it.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 49) {
					Vec3 at = mob.position(), way = com.civilcraft.slayer.Kit.flat(player.position().subtract(at));
					Telegraph.cone((ServerLevel) mob.level(), at, way, 80, 6, 26, 0xD0A050).onFire(() -> {
						Vec3 now = player.position().subtract(at);
						if (player.isAlive() && now.horizontalDistance() <= 6 && com.civilcraft.slayer.Kit.flat(now).dot(way) > 0.76) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.1).knockback(0));
						}
					});
					Acts.sound(mob, "block.iron_trapdoor.open", 1.2, 0.7);
				}
			}), Look.suit("fallenoff_wrecker").withHead());
		local(nut, 6);
		local(curl, 4);
		hunter(wrecker);
		assembly = kit.creature(CopyBoss.body("fallenoff_assembly", "The Assembly", EntityTypes.ZOMBIE, 3.0), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new TheAssembly(this, level, centre, participants);
	}

	/**
	 * The Assembly: the machine every part is trying to be. It takes parts off the land to build itself and the more it has the less a
	 * hit hurts it. A hit that costs it a hundredth of its health shakes a part loose. It calls parts in along four lanes, turns a cross of
	 * lines a quarter turn under you and, late in the fight, lets go of everything at once and stands bare and stunned.
	 */
	private static final class TheAssembly extends CopyBoss {
		private int parts;
		private int beat;
		private double shed;
		private double last = -1;
		private boolean dirty;
		private Body shown;

		TheAssembly(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, assembly, level, centre, participants, rare("fallenoff_odd_washer", 0.06), rare("fallenoff_spare_nut", 0.06));
			basicAttack(pct(9), 1.7);
			move(takeUp(), 1.7, 13);
			move(quarterTurn(), 1.8, 14);
			move(circles("Loose Nuts", 0xB8A888, 3.0, 12, Blk.of("cc:fallenoff_nut_heap"), target -> {
				List<Vec3> spots = round(target.position(), 5, 4.5, boss().getRandom().nextDouble() * 6);
				spots.add(target.position());
				return spots;
			}), 1.4, 9);
			move(lanes("Girder Fall", 0xA0A8B0, 2.2, 14, target -> {
				Vec3 way = com.civilcraft.slayer.Kit.flat(target.position().subtract(boss().position()));
				Vec3 side = new Vec3(-way.z, 0, way.x).scale(3.2);
				return List.of(boss().position().add(side), boss().position().add(side).add(way.scale(28)), boss().position().subtract(side),
					boss().position().subtract(side).add(way.scale(28)));
			}), 1.5, 8);
			move(dropEverything().fromPhase(2), 2.0, 26);
			phase(0.6, () -> {
				say("&7Something has fallen in from the yard. It is the right size.");
				parts = Math.min(MAX_PARTS, parts + 4);
				dirty = true;
				call(nut, 2, 9);
			});
			phase(0.3, () -> {
				say("&7The curls have started to wind round it.");
				call(curl, 2, 9);
			});
		}

		/** Four lanes run in from the edge of the floor to the boss. Whatever is on them is struck, and when they have landed it has two more parts. */
		private Move takeUp() {
			return Move.of("Take Up", (fight, target, windup) -> {
				Vec3 at = boss().position();
				for (Vec3 end : round(at, 4, 22, boss().getRandom().nextDouble() * 6)) {
					Telegraph mark = Telegraph.line(level(), end, at, 2.2, windup, 0xB89C5C);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(12), 0.5, end);
						Sfx.line(level(), end.add(0, 0.6, 0), at.add(0, 0.6, 0), ParticleTypes.CRIT, 0.6);
					});
				}
				fight.after(windup + 2, () -> {
					parts = Math.min(MAX_PARTS, parts + 2);
					dirty = true;
					Acts.sound(boss(), "block.chain.place", 2, 0.7);
				});
			});
		}

		/** A cross of four lines out from the boss. When it has gone off a second cross turns up between the arms of the first. */
		private Move quarterTurn() {
			return Move.of("Quarter Turn", (fight, target, windup) -> {
				Vec3 at = boss().position();
				double turn = boss().getRandom().nextDouble() * 6;
				for (Vec3 end : round(at, 4, 26, turn)) {
					Telegraph mark = Telegraph.line(level(), at, end, 2.4, windup, 0xC8B070);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(13), 0.6, at);
						Acts.sound(boss(), "block.chain.hit", 2, 0.8);
					});
				}
				fight.after(windup + 2, () -> {
					Acts.sound(boss(), "block.grindstone.use", 2, 0.6);
					for (Vec3 end : round(at, 4, 26, turn + Math.PI / 4)) {
						Telegraph mark = Telegraph.line(level(), at, end, 2.4, 26, 0xC8B070);
						fight.mark(mark, () -> {
							fight.hit(mark, pct(13), 0.6, at);
							Acts.sound(boss(), "block.chain.hit", 2, 1.0);
						});
					}
				});
			});
		}

		/** A wide ring goes off round the boss with a safe space at the foot of it. Every part falls, two walk off and it stands bare for three and a half seconds. */
		private Move dropEverything() {
			return Move.of("Drop Everything", (fight, target, windup) -> {
				Vec3 at = boss().position();
				Telegraph mark = Telegraph.ring(level(), at, 5, 24, windup, 0xA0A8B0);
				Acts.sound(boss(), "entity.iron_golem.damage", 2, 0.5);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(24), 0.9, at);
					Acts.sound(boss(), "block.anvil.land", 3, 0.5);
					Sfx.burst(level(), at.add(0, 4, 0), ParticleTypes.CLOUD, 40, 0.6);
					parts = 0;
					shed = 0;
					dirty = true;
					call(nut, 2, 7);
					fight.stun(70);
				});
			});
		}

		@Override
		protected double damageTakenScale() {
			return Math.max(0.5, 1 - 0.04 * parts);
		}

		@Override
		protected void tickBody() {
			beat++;
			double now = healthFraction();
			if (last >= 0 && now < last) {
				shed += last - now;
				while (shed >= 0.01 && parts > 0) {
					shed -= 0.01;
					parts--;
					dirty = true;
					Vec3 off = boss().position().add(boss().getRandom().nextGaussian() * 3, 4, boss().getRandom().nextGaussian() * 3);
					Sfx.burst(level(), off, ParticleTypes.CRIT, 8, 0.4);
					Acts.sound(boss(), "block.chain.break", 1.4, 0.9 + boss().getRandom().nextFloat() * 0.3);
				}
			}
			last = now;
			if (beat % 80 == 0 && parts < MAX_PARTS && !stunned()) {
				parts++;
				dirty = true;
				Vec3 from = boss().position().add(Math.cos(beat) * 14, 0.5, Math.sin(beat) * 14);
				Sfx.line(level(), from, boss().position().add(0, 2, 0), ParticleTypes.ELECTRIC_SPARK, 0.7);
				Acts.sound(boss(), "block.chain.place", 1.5, 0.8);
			}
			if (dirty && beat % 4 == 0) {
				dirty = false;
				if (shown != null) {
					shown.stop();
				}
				shown = assemble();
				shown.start();
			}
		}

		private record Bit(BlockState state, double right, double up, double ahead, float w, float h, float d, float spin) {
		}

		/** What each of the twelve parts is, in the order it is found. */
		private static List<List<Bit>> pieces() {
			BlockState iron = Blk.of("iron_block"), dark = Blk.of("black_concrete"), grey = Blk.of("light_gray_concrete"), rust = Blk.of("orange_concrete"), cop = Blk.of("copper_block"),
				old = Blk.of("oxidized_copper"), gold = Blk.of("gold_block"), plate = Blk.of("cc:fallenoff_scrap_plate");
			return List.of(
				List.of(new Bit(iron, -2.6, 4.2, 0, 0.8f, 5.6f, 0.8f, 0)),
				List.of(new Bit(iron, 2.6, 4.8, 0.3, 0.8f, 6.8f, 0.8f, 0)),
				List.of(new Bit(dark, 3.4, 1.5, 1.6, 2.8f, 2.8f, 0.8f, 20), new Bit(grey, 3.4, 1.5, 1.6, 0.8f, 0.8f, 1.0f, 0)),
				List.of(new Bit(iron, 0.4, 8.2, 1.2, 0.5f, 0.5f, 7.0f, 0)),
				List.of(new Bit(dark, 0, 7.0, -2.4, 2.0f, 2.0f, 2.0f, 0)),
				List.of(new Bit(cop, -2.8, 6.0, -0.2, 2.0f, 2.0f, 0.5f, 45), new Bit(old, -2.8, 6.0, -0.2, 1.0f, 1.0f, 0.7f, 0)),
				List.of(new Bit(iron, 0, 4.4, -3.3, 0.4f, 3.2f, 0.4f, 0), new Bit(iron, 0, 6.0, -3.0, 0.4f, 0.4f, 1.6f, 0)),
				List.of(new Bit(grey, -3.2, 1.5, 2.0, 1.8f, 1.8f, 1.8f, 0), new Bit(dark, -3.2, 2.6, 2.0, 0.6f, 0.9f, 0.6f, 0)),
				List.of(new Bit(plate, 3.6, 1.3, -1.2, 0.4f, 2.4f, 3.6f, 0), new Bit(dark, 3.6, 2.5, -1.2, 0.5f, 0.3f, 3.8f, 0)),
				List.of(new Bit(rust, -1.8, 3.4, 3.2, 2.2f, 1.2f, 1.6f, 0)),
				List.of(new Bit(cop, 1.6, 5.4, 2.4, 0.6f, 0.6f, 3.6f, 0)),
				List.of(new Bit(gold, 0, 9.4, 0, 0.9f, 0.9f, 0.9f, 45)));
		}

		private Body assemble() {
			BlockState nuts = Blk.of("cc:fallenoff_nut_heap"), plate = Blk.of("cc:fallenoff_scrap_plate"), grease = Blk.of("cc:fallenoff_sump_grease");
			Body machine = Body.on(boss())
				.block(nuts, 0, 1.4, 0, 5.2f, 2.8f, 5.2f).block(plate, 0, 3.4, 0, 3.4f, 1.6f, 3.4f).block(grease, 0, 0.5, 2.8, 2.0f, 1.0f, 1.2f)
				.block(plate, -1.8, 0.6, -0.4, 1.2f, 1.2f, 1.6f).block(plate, 1.8, 0.6, -0.4, 1.2f, 1.2f, 1.6f);
			List<List<Bit>> all = pieces();
			for (int i = 0; i < Math.min(parts, all.size()); i++) {
				for (Bit each : all.get(i)) {
					machine.block(each.state(), each.right(), each.up(), each.ahead(), each.w(), each.h(), each.d(), each.spin());
				}
			}
			return machine;
		}

		@Override
		protected void dress() {
			hideBody(boss());
			parts = 3;
			shown = assemble();
			shown.start();
			onCleanup(() -> {
				if (shown != null) {
					shown.stop();
				}
			});
		}
	}
}
