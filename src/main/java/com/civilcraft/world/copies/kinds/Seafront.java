package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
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
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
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
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy E3, Seafront. Subject: the reflection in the water of D-3, taken the right way up. The town The Surface showed, standing on
 * dry ground and wet through: a promenade, a shingle beach, a shallow sea with a boardwalk across it and chalk cliffs behind. The sky
 * is the underside of a sheet of shallow water and small upside down people stand on it and wave. The one thing only this copy does
 * is its windows: leave something on a sill and a hand behind the glass takes it and puts out what it would be in a reflection.
 */
public final class Seafront extends Copy {
	private static final String[] PARTS = {"promenade", "shingle", "shallows", "chalk_cliffs"};
	private static final String[] ORES = {"seafront_dripiron", "seafront_soakstone", "seafront_pierbrass", "seafront_rippleglass"};
	private static final String TAKEN = "seafront_taken";
	private static final int BASE = 90;
	private static final int SEA = 84;
	private static final int DECK = 91;
	private static final int CEIL = 222;
	private static final int FOAM = 0xBFE9F4;
	private static final int DEEP = 0x3C7FA8;
	private static final int FLAG = 0xD8402C;
	private static final Map<UUID, Vec3> PREV = new HashMap<>();
	private static final Map<UUID, Integer> POINT = new HashMap<>();
	private static final Map<UUID, Boolean> DRY = new HashMap<>();
	private static Acts acts;
	private static BlockState sillState;
	private static MobType bather;
	private static MobType sitter;
	private static MobType body;

	public Seafront() {
		super(Letter.E, 3, "Seafront", 0x6FB6C8);
	}

	@Override
	public String subject() {
		return "the reflection in the water of D-3, taken the right way up";
	}

	@Override
	public String subjectPlace() {
		return "seafront_the_reflection";
	}

	@Override
	public String thinPointPlace() {
		return "seafront_drop_hole";
	}

	@Override
	public String postPlace() {
		return "seafront_post";
	}

	@Override
	public String arrival() {
		return "Reading: wet. Everything is the right way up and the sky is a little too close.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:seafront_chalk", "cc:seafront_shingle", "deepslate");
	}

	@Override
	public String bossPlace() {
		return "seafront_pier_end";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Front(seed);
	}

	private static BlockState sill() {
		if (sillState == null) {
			sillState = Blk.of("cc:seafront_sill_stone");
		}
		return sillState;
	}

	// what happens to somebody here, once a second

	/**
	 * Four small things. Ripples go out a step ahead of whoever is walking. People in the sky wave and now and then one of them points
	 * at what is behind you. Once a day the town clock reads right and the whole town is dry for a minute. Anything left on a sill is
	 * taken by a hand behind the glass.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		Vec3 here = player.position();
		boolean dry = dryMinute(level);
		noticeDry(player, level, dry);
		if (!dry) {
			ripple(player, level, here);
		}
		figures(player, level, here);
		windows(player, level, dry);
		if (acts != null && dry) {
			acts.buff(player, "seafront_dry", 3.5, DEFENSE, 60, SPEED, 15);
		}
	}

	private static boolean dryMinute(ServerLevel level) {
		long t = level.getGameTime() % 24000L;
		return t >= 3000L && t < 4200L;
	}

	private static void noticeDry(ServerPlayer player, ServerLevel level, boolean dry) {
		Boolean was = DRY.put(player.getUUID(), dry);
		if (dry && !Boolean.TRUE.equals(was)) {
			Acts.sound(player, "block.bell.use", 1.6, 0.6);
			Sfx.burst(level, player.position().add(0, 1, 0), ParticleTypes.WHITE_ASH, 30, 0.6);
			player.sendSystemMessage(Component.literal("The town clock has just read right. Everything is dry."));
		}
	}

	/** A ring on the ground one step ahead of where you are going, a moment before you get there. */
	private static void ripple(ServerPlayer player, ServerLevel level, Vec3 here) {
		Vec3 prev = PREV.put(player.getUUID(), here);
		if (prev == null) {
			return;
		}
		Vec3 way = new Vec3(here.x - prev.x, 0, here.z - prev.z);
		if (way.lengthSqr() < 1.4 || level.getRandom().nextInt(4) != 0) {
			return;
		}
		Vec3 spot = here.add(way.normalize().scale(1.7));
		Sfx.circle(level, spot.add(0, 0.1, 0), 0.9, ParticleTypes.SPLASH, 10);
		Acts.sound(level, spot, "block.water.ambient", 0.5, 1.5);
	}

	/**
	 * Small upside down figures stand on the underside of the sky about every fifty blocks. The two nearest are drawn with light and
	 * wave. Rarely the nearest stops waving and points the way you came.
	 */
	private static void figures(ServerPlayer player, ServerLevel level, Vec3 here) {
		int cell = 56;
		long gx = Math.floorDiv((int) here.x, cell), gz = Math.floorDiv((int) here.z, cell);
		List<Vec3> near = new ArrayList<>();
		for (long dx = -1; dx <= 1; dx++) {
			for (long dz = -1; dz <= 1; dz++) {
				long ix = gx + dx, iz = gz + dz;
				if (Noise.unit(Noise.hash(4402, ix, iz)) < 0.65) {
					Vec3 at = new Vec3((ix + Noise.unit(Noise.hash(4403, ix, iz))) * cell, CEIL - 1.5, (iz + Noise.unit(Noise.hash(4404, ix, iz))) * cell);
					if (Math.hypot(at.x - here.x, at.z - here.z) < 70) {
						near.add(at);
					}
				}
			}
		}
		near.sort(Comparator.comparingDouble(at -> Math.hypot(at.x - here.x, at.z - here.z)));
		int left = POINT.getOrDefault(player.getUUID(), 0);
		if (left <= 0 && !near.isEmpty() && level.getRandom().nextInt(240) == 0) {
			left = 8;
		}
		Vec3 look = player.getLookAngle();
		Vec3 behind = new Vec3(-look.x, 0, -look.z);
		behind = behind.lengthSqr() < 0.01 ? new Vec3(0, 0, 1) : behind.normalize();
		for (int i = 0; i < Math.min(2, near.size()); i++) {
			figure(level, near.get(i), here, i == 0 && left > 0 ? behind : null);
		}
		POINT.put(player.getUUID(), Math.max(0, left - 1));
	}

	/** One figure, head down: legs on the ceiling, a body, a ring for a head, one arm that hangs and one that waves or points. */
	private static void figure(ServerLevel level, Vec3 feet, Vec3 watcher, Vec3 point) {
		Vec3 face = new Vec3(watcher.x - feet.x, 0, watcher.z - feet.z);
		face = face.lengthSqr() < 0.01 ? new Vec3(1, 0, 0) : face.normalize();
		Vec3 right = new Vec3(-face.z, 0, face.x);
		Vec3 hip = feet.add(0, -3.2, 0), neck = hip.add(0, -3.0, 0);
		var spark = ParticleTypes.END_ROD;
		Sfx.line(level, feet.add(right.scale(0.7)), hip, spark, 0.7);
		Sfx.line(level, feet.add(right.scale(-0.7)), hip, spark, 0.7);
		Sfx.line(level, hip, neck, spark, 0.7);
		Sfx.circle(level, neck.add(0, -1.1, 0), 0.7, spark, 8);
		Sfx.line(level, neck, neck.add(right.scale(-1.2)).add(0, 2.2, 0), spark, 0.7);
		Vec3 hand;
		if (point != null) {
			hand = neck.add(point.scale(3.6)).add(0, -0.4, 0);
		} else {
			double swing = Math.sin(level.getGameTime() * 0.35);
			hand = neck.add(right.scale(1.3 + swing * 1.1)).add(0, -2.1, 0);
		}
		Sfx.line(level, neck, hand, spark, 0.5);
	}

	/** A hand behind the glass takes whatever has sat on a sill for two seconds and puts out what it would be in a reflection. */
	private void windows(ServerPlayer player, ServerLevel level, boolean dry) {
		for (ItemEntity item : level.getEntitiesOfClass(ItemEntity.class, player.getBoundingBox().inflate(14, 8, 14))) {
			if (item.getAge() < 40 || !item.onGround() || item.entityTags().contains(TAKEN)) {
				continue;
			}
			if (!level.getBlockState(item.blockPosition().below()).is(sill().getBlock())) {
				continue;
			}
			item.addTag(TAKEN);
			Vec3 at = item.position();
			for (int i = 0; i < 3; i++) {
				Tasks.later(i * 9, () -> {
					Acts.sound(level, at, "block.glass.hit", 0.9, 1.0 + level.getRandom().nextDouble() * 0.2);
					Sfx.burst(level, at.add(0, 0.5, 0), ParticleTypes.SPLASH, 4, 0.1);
				});
			}
			Tasks.later(34, () -> handBack(level, item, dry));
		}
	}

	private static void handBack(ServerLevel level, ItemEntity item, boolean dry) {
		if (!item.isAlive()) {
			return;
		}
		ItemStack stack = item.getItem();
		if (stack.isDamaged()) {
			ItemStack mended = stack.copy();
			mended.setDamageValue(0);
			item.setItem(mended);
			Acts.sound(level, item.position(), "block.anvil.use", 0.5, 1.6);
			Sfx.burst(level, item.position().add(0, 0.5, 0), ParticleTypes.HAPPY_VILLAGER, 8, 0.3);
			return;
		}
		String id = CustomItems.idOf(stack);
		if (id == null) {
			return;
		}
		String kind = id.startsWith("raw_") ? "raw_" : id.startsWith("pure_") ? "pure_" : null;
		int index = -1;
		for (int i = 0; kind != null && i < ORES.length; i++) {
			if (id.equals(kind + ORES[i])) {
				index = i;
			}
		}
		if (index < 0) {
			return;
		}
		RandomSource random = level.getRandom();
		double share = dry ? 1.0 : 0.3 + random.nextDouble() * 0.5;
		Map<String, Integer> out = new HashMap<>();
		int swapped = 0;
		for (int i = 0; i < stack.getCount(); i++) {
			if (random.nextDouble() < share) {
				out.merge(kind + ORES[(index + 1 + random.nextInt(3)) % ORES.length], 1, Integer::sum);
				swapped++;
			}
		}
		int kept = stack.getCount() - swapped;
		if (kept <= 0) {
			item.discard();
		} else {
			item.setItem(stack.copyWithCount(kept));
		}
		out.forEach((result, count) -> {
			ItemEntity back = new ItemEntity(level, item.getX(), item.getY() + 0.2, item.getZ(), CustomItems.stack(result, count));
			back.addTag(TAKEN);
			level.addFreshEntity(back);
		});
		Acts.sound(level, item.position(), "entity.generic.splash", 0.8, 1.4);
		Sfx.burst(level, item.position().add(0, 0.5, 0), ParticleTypes.SPLASH, 14, 0.3);
	}

	// the land

	/**
	 * Four kinds of ground in cells about 240 blocks across. The promenade is a town of terraced blocks with streets between them, a
	 * kerb of chalk and puddles that do not dry. The shingle is wet grey banks with groynes across them. The shallows are the sea, an
	 * arm deep, with sandbars. The cliffs are chalk bluffs up to eighty blocks over the street with sea caves bored in them. A
	 * boardwalk on piles crosses anything lower than itself every hundred and sixty blocks. Over everything is a sheet of glass at
	 * the height of the sky, a little wavy: the underside of a shallow pool.
	 */
	private static final class Front extends Land {
		private final BlockState pave = b("cc:seafront_wet_pave"), shingle = b("cc:seafront_shingle"), chalk = b("cc:seafront_chalk"), bed = b("bedrock"), water = b("water"),
			air = b("air"), moss = b("moss_block"), plank = b("dark_oak_planks"), pile = b("stripped_dark_oak_log[axis=y]"), fence = b("dark_oak_fence"), lantern = b("lantern"),
			sheet = b("light_blue_stained_glass"), wrack = b("dried_kelp_block"), kerb = b("white_concrete"), stripe = b("red_concrete"), rope = b("white_wool"),
			buoy = b("orange_concrete"), canvasA = b("cyan_wool"), canvasB = b("white_wool"), frame = b("stripped_dark_oak_log[axis=x]"), gorse = b("azalea_leaves[persistent=true]"),
			bloom = b("flowering_azalea_leaves[persistent=true]"), drip = b("light_blue_stained_glass"), wall = b("white_concrete"), cream = b("white_terracotta"),
			trim = b("cyan_terracotta"), glass = b("glass_pane"), railIron = b("iron_bars"), stoneSill = b("cc:seafront_sill_stone"), post = b("stripped_dark_oak_log[axis=y]");

		Front(long seed) {
			super(seed);
		}

		@Override
		public int seaLevel() {
			return SEA + 1;
		}

		/** Everything one column needs to know about the ground there. */
		private final class Here {
			int kind;
			double h;
			boolean street;
			boolean puddle;
			boolean deck;
			boolean edge;

			Here(int x, int z) {
				Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 240);
				kind = (int) (cell.roll(1) * 4);
				double blend = Noise.step(2, 46, cell.edge());
				double own;
				switch (kind) {
					case 0 -> {
						street = Math.floorMod(x, 40) < 4 || Math.floorMod(z, 40) < 4;
						int plot = (int) (Noise.unit(Noise.hash(seed ^ 21, Math.floorDiv(x, 40), Math.floorDiv(z, 40))) * 3) * 4;
						own = street ? BASE : BASE + 1 + plot;
						puddle = Noise.at(seed ^ 7, x, z, 9) > 0.55;
					}
					case 1 -> own = SEA - 3 + 12 * Math.pow(Math.max(0, 0.5 + 0.5 * Noise.layers(seed ^ 31, x, z, 90, 3)), 1.3) + (Math.floorMod(x, 70) < 3 ? 3 : 0);
					case 2 -> {
						own = SEA - 4 - 2 * Noise.at(seed ^ 41, x, z, 30);
						if (Noise.ridge(seed ^ 42, x, z, 36) > 0.88) {
							own += 4;
						}
					}
					default -> own = BASE + 14 + 60 * Math.pow(Math.max(0, 0.5 + 0.5 * Noise.layers(seed ^ 81, x, z, 120, 3)), 1.5) + 8 * Noise.ridge(seed ^ 82, x, z, 40);
				}
				h = Noise.mix(BASE, own, blend);
				int band = Math.floorMod(z, 160);
				deck = band >= 78 && band <= 82 && Math.round(h) < DECK;
				edge = band == 78 || band == 82;
				if (deck) {
					puddle = false;
				}
			}

			int ground() {
				return (int) Math.round(h);
			}

			int top() {
				return deck ? DECK : puddle ? ground() - 1 : ground();
			}
		}

		@Override
		public int surface(int x, int z) {
			return new Here(x, z).top();
		}

		@Override
		public int biome(int x, int z) {
			return (int) (Noise.cell(seed ^ 1, x, z, 240).roll(1) * 4);
		}

		@Override
		public void column(Column c) {
			Here h = new Here(c.x, c.z);
			int top = h.top();
			int ground = h.deck ? h.ground() : top;
			c.set(c.minY, bed);
			c.fill(c.minY + 1, ground, chalk);
			for (int y = c.minY + 2; y < ground - 4; y++) {
				if (Math.floorMod(y * 3 + (c.x >> 2), 19) == 0) {
					c.set(y, shingle);
				}
			}
			if (h.kind == 3) {
				// Sea caves where two slow fields cross zero.
				for (int y = -30; y < ground - 8; y += 4) {
					double a = Noise.at(seed ^ 31, c.x, y, c.z, 40), b = Noise.at(seed ^ 32, c.x, y, c.z, 40);
					if (Math.abs(a) < 0.07 && Math.abs(b) < 0.07) {
						c.fill(y, y + 3, air);
					}
				}
			}
			switch (h.kind) {
				case 0 -> {
					c.fill(ground - 2, ground, pave);
					if (!h.street && Noise.at(seed ^ 8, c.x, c.z, 7) > 0.2) {
						c.set(ground, chalk);
					}
					if (h.puddle) {
						c.fill(top + 1, top + 1, water);
					}
				}
				case 1 -> c.fill(ground - 3, ground, shingle);
				case 2 -> c.fill(ground - 2, ground, shingle);
				default -> {
					c.fill(ground - 2, ground, chalk);
					c.set(ground, Noise.at(seed ^ 83, c.x, c.z, 20) > 0.45 ? moss : chalk);
				}
			}
			if (ground < SEA) {
				c.fill(ground + 1, SEA, water);
			}
			if (h.deck) {
				if (h.edge && Math.floorMod(c.x, 4) == 0) {
					c.fill(ground + 1, DECK - 1, pile);
				}
				c.set(DECK, Math.floorMod(c.x, 5) == 0 ? frame : plank);
				if (h.edge) {
					c.set(DECK + 1, fence);
					if (Math.floorMod(c.x, 12) == 0) {
						c.set(DECK + 2, lantern);
					}
				}
			}
			c.set(CEIL + (int) Math.round(2 * Noise.at(seed ^ 9, c.x, c.z, 26)), sheet);
		}

		@Override
		public void dress(Dresser d) {
			// The promenade: lamp standards, shopfronts with sills, stacked deckchairs and water drips going up.
			d.scatter(0.5, 0, (x, y, z) -> {
				d.post(x, y, z, 7, post);
				d.set(x, y + 7, z, lantern);
				d.set(x + 1, y + 6, z, fence);
				d.set(x - 1, y + 6, z, fence);
			});
			d.scatter(0.35, 0, (x, y, z) -> facade(d, x, y, z));
			d.scatter(0.5, 0, (x, y, z) -> d.blob(x, y, z, d.range(1.6, 2.6), 1.6, d.range(1.6, 2.6), 0.4, false, d.range(0, 1) == 0 ? canvasA : canvasB));
			d.scatter(0.4, 0, (x, y, z) -> d.spike(x, y, z, 0.9, d.range(5, 11), 0.0, 0.0, drip));
			d.scatter(0.3, 0, (x, y, z) -> d.beam(x, y + 3, z, x + d.range(8, 14), y + 3, z, 0.5, 0.5, railIron));
			// The shingle: upturned boats, wrack along the tide line, groyne posts and drips going up.
			d.scatter(0.25, 1, (x, y, z) -> d.arch(x, y - 1, z, d.range(0.0, Math.PI), d.range(9.0, 14.0), d.range(4.0, 7.0), 0.8, plank));
			d.scatter(0.5, 1, (x, y, z) -> d.patch(x, y, z, 5, 9, wrack));
			d.scatter(0.5, 1, (x, y, z) -> d.post(x, y, z, d.range(3, 6), pile));
			d.scatter(0.4, 1, (x, y, z) -> d.spike(x, y, z, 0.8, d.range(4, 9), 0.0, 0.0, drip));
			// The shallows: piles, buoys and the bars that show at low tide.
			d.scatter(0.4, 2, (x, y, z) -> d.post(x, y, z, d.range(3, 5), pile));
			d.scatter(0.25, 2, (x, y, z) -> {
				d.blob(x, y, z, 1.6, 1.4, 1.6, 0.2, false, buoy);
				d.set(x, y + 2, z, stripe);
				d.set(x, y + 3, z, lantern);
			});
			d.scatter(0.3, 2, (x, y, z) -> d.spike(x, y, z, 0.8, d.range(5, 10), 0.0, 0.0, drip));
			// The cliffs: chalk arches, gorse, white faces and lights where somebody once walked.
			d.scatter(0.4, 3, (x, y, z) -> d.arch(x, y - 1, z, d.range(0.0, Math.PI), d.range(14.0, 24.0), d.range(8.0, 14.0), 1.4, chalk));
			d.scatter(0.8, 3, (x, y, z) -> d.blob(x, y, z, d.range(2.0, 3.5), 1.4, d.range(2.0, 3.5), 0.3, false, d.range(0, 3) == 0 ? bloom : gorse));
			d.scatter(0.3, 3, (x, y, z) -> {
				d.post(x, y, z, 5, post);
				d.set(x, y + 5, z, lantern);
			});
			d.scatter(0.5, 3, (x, y, z) -> d.spike(x, y, z, 1.0, d.range(6, 14), 0.0, 0.0, drip));
		}

		/** A shopfront on its own: a white wall with two windows, each with a stone sill that sticks out on both sides. */
		private void facade(Dresser d, int x, int y, int z) {
			for (int i = 0; i < 9; i++) {
				for (int j = 0; j < 7; j++) {
					boolean window = (i >= 1 && i <= 3 || i >= 5 && i <= 7) && j >= 2 && j <= 4;
					d.set(x + i, y + j, z, window ? glass : j == 6 ? cream : wall);
				}
				if (i >= 1 && i <= 3 || i >= 5 && i <= 7) {
					d.set(x + i, y + 1, z - 1, stoneSill);
					d.set(x + i, y + 1, z, stoneSill);
					d.set(x + i, y + 1, z + 1, stoneSill);
				}
			}
			for (int j = 0; j < 7; j++) {
				d.set(x, y + j, z, trim);
				d.set(x + 4, y + j, z, trim);
				d.set(x + 8, y + j, z, trim);
			}
			d.set(x + 2, y + 7, z, stripe);
			d.set(x + 6, y + 7, z, rope);
		}
	}

	// what is in it

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("seafront_wet_pave", "Wet Paving", 1.2, 0, "It has never been dry. It has never been dirty either. The rain washes it and does not stay.");
		kit.block("seafront_shingle", "Wet Shingle", 0.9, 0, "Grey stones the size of eggs. They shift under the foot and settle again behind it.");
		kit.block("seafront_sill_stone", "Sill Stone", 1.0, 0, "A window ledge, pale and worn in the middle. Something has stood on it a great many times.");
		kit.block("seafront_chalk", "Cliff Chalk", 1.1, 0, "White and damp. It leaves a line on whatever it touches and nobody in the town minds.");
		kit.ore("seafront_dripiron", "Dripiron", 0, -20, 130, 0, Items.IRON_INGOT, "Iron that was dripping when it was made. It still is, slowly, upwards.");
		kit.ore("seafront_soakstone", "Soakstone", 1, -40, 120, 0, Items.PRISMARINE_SHARD, "A stone that holds more water than it is. Squeezed, it gives back the sea.");
		kit.ore("seafront_pierbrass", "Pierbrass", 2, -64, 60, 2, Items.GOLD_INGOT, "Brass from the rails and the tills. It is warm where hands were and cold where they were not.");
		kit.ore("seafront_rippleglass", "Rippleglass", 3, -64, 0, 4, Items.PRISMARINE_CRYSTALS, "Glass with a ring frozen in it. The ring is a moment late.");
		kit.part("seafront_whistle", "Lifeguard's Whistle", Items.IRON_NUGGET, "One blast and everybody is out of the water. Nobody asks what is still in it.");

		kit.armour("seafront_deckchair", "Deckchair", new String[] {"Upward Sou'wester", "Deckchair Coat", "Oilskin Waders", "Boardwalk Boots"}, 0xE6C03A, 1.0,
				"A deckchair frame folded flat on the back with its striped canvas. The oilskin is yellow and the hat drips toward the sky.", HEALTH, 40, DEFENSE, 20)
			.two("Oilskin. +40 Defense and +20 Health.", DEFENSE, 40, HEALTH, 20)
			.four("Deckchair: while you sneak you have 80 more Defense and mend 1% of your health every two seconds. Backwash: when you are hit and have not been for ten seconds everything within six blocks is dragged to your feet and cut for 170.", STRENGTH, 40)
			.always(player -> {
				if (player.isShiftKeyDown()) {
					act.buff(player, "seafront_chair", 1.5, DEFENSE, 80);
					if (Acts.every(player, "seafront_chair", 2)) {
						Acts.heal(player, 0.01);
					}
				}
				if (Acts.every(player, "seafront_hat", 1)) {
					Sfx.burst(player.level(), player.position().add(0, 2.0, 0), ParticleTypes.BUBBLE_POP, 2, 0.05);
				}
			})
			.on(1, Kit.onHurt("Backwash", 10, "With the whole set worn, a hit after ten quiet seconds drags everything within six blocks to your feet and cuts it for 170.", (player, attacker) -> {
				if (Gear.setForm(player, "seafront_deckchair") <= 0) {
					return;
				}
				Vec3 at = player.position();
				Gear.nearby(player.level(), at, 6, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 170);
					if (!Gear.resistsControl(each)) {
						Vec3 in = at.subtract(each.position());
						each.setDeltaMovement(in.lengthSqr() < 0.1 ? Vec3.ZERO : in.normalize().scale(1.1).add(0, 0.25, 0));
						each.needsSync = true;
					}
				});
				Sfx.circle(player.level(), at.add(0, 0.3, 0), 6, ParticleTypes.SPLASH, 50);
				Acts.sound(player, "entity.generic.splash", 1.4, 0.6);
			})).winged().make();

		kit.gear("seafront_railing", "Railing Length", ItemKind.SWORD, true, "A section of promenade rail with its scrolls still on. Whoever carried it off had to take the post too.",
			List.of(Kit.click("Swell", 60, 9, "A long line of water runs ahead of you for ten blocks and three across. Everything in it is cut for 250 and thrown off its feet.", player -> {
				List<LivingEntity> hit = act.lance(player, 0x8AD4F0, 10, 3, 250);
				hit.forEach(each -> {
					if (!Gear.resistsControl(each)) {
						each.setDeltaMovement(0, 0.95, 0);
						each.needsSync = true;
					}
				});
				Acts.sound(player, "entity.generic.splash", 1.4, 0.7);
			})), DAMAGE, 210, STRENGTH, 85, CRIT_DAMAGE, 45, SPEED, 8);
		kit.gear("seafront_whelk_pin", "Whelk Pin", ItemKind.DAGGER, false, "Made for getting whelks out of their shells. It does the same for most things.",
			List.of(Kit.onHit("Prise", 6, "A hit pulls the target two blocks toward you and cuts it for 150. It needs six seconds between.", (player, target) -> {
				Vec3 in = player.position().subtract(target.position());
				if (!Gear.resistsControl(target) && in.lengthSqr() > 0.01) {
					target.setDeltaMovement(in.normalize().scale(0.9).add(0, 0.25, 0));
					target.needsSync = true;
				}
				act.strike(player, target, 150);
				Acts.sound(player, "block.gravel.break", 1.2, 1.4);
			})), DAMAGE, 150, STRENGTH, 70, CRIT_CHANCE, 20, CRIT_DAMAGE, 60, SPEED, 12);
		kit.gear("seafront_boat_hook", "Boat Hook", ItemKind.SPEAR, false, "For fetching a mooring line. It has been used on harder things.",
			List.of(Kit.click("Gaff", 55, 8, "Hooks everything in a line twelve blocks long and drags it to your feet. It is cut for 240 and slowed for two seconds.", player -> {
				List<LivingEntity> hit = act.lance(player, 0xC8A050, 12, 2.2, 240);
				Vec3 at = player.position();
				hit.forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Vec3 in = at.subtract(each.position());
						each.setDeltaMovement(in.lengthSqr() < 0.1 ? Vec3.ZERO : in.normalize().scale(1.3).add(0, 0.2, 0));
						each.needsSync = true;
					}
					Acts.effect(each, MobEffects.SLOWNESS, 2, 3);
				});
				Acts.sound(player, "item.trident.return", 1.2, 0.9);
			})), DAMAGE, 178, STRENGTH, 85, SPEED, 10);
		kit.gear("seafront_anchor", "Small Anchor", ItemKind.AXE, false, "Too small for any boat. It has been working out what else it is for.",
			List.of(Kit.click("Drop Anchor", 70, 11, "You jump. A moment later the anchor comes down where you land and everything within five blocks is cut for 330.", player -> {
				Acts.leap(player, 0.4, 0.9);
				Tasks.later(10, () -> {
					Vec3 at = player.position();
					act.blast(player, at, 0x3C7FA8, 5, 12, 330, hit -> Acts.sound(player, "block.anvil.land", 1.2, 0.6));
				});
				Acts.sound(player, "entity.generic.splash", 1.0, 0.6);
			})), DAMAGE, 215, STRENGTH, 95, DEFENSE, 15);
		kit.gear("seafront_telescope", "Brass Telescope", ItemKind.STAFF, false, "A coin in the slot buys a minute of the view. There is no slot and the view comes anyway.",
			List.of(Kit.click("Sight", 65, 10, "Whatever you are looking at within thirty blocks is marked. Everything within four blocks of the mark is cut for 190 and glows for eight seconds.", player -> {
				Vec3 at = Acts.aim(player, 30);
				act.blast(player, at, 0xC8A050, 4, 14, 190, hit -> hit.forEach(each -> Acts.effect(each, MobEffects.GLOWING, 8, 1)));
				Acts.sound(player, "block.amethyst_block.chime", 1.2, 1.6);
			})), DAMAGE, 84, INTELLIGENCE, 230);

		kit.tool(ItemKind.PICKAXE, "seafront_winkle_pick", "Winkle Pick", "A pin on a stick for the rock pools. It has found some rock that is not in the pools.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "seafront_driftwood_axe", "Driftwood Axe", "Grey and smooth. The sea did most of the work and left the edge.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "seafront_sand_spade", "Sand Spade", "Tin, with a red rim. It was bought for a child and has dug a good deal more than a castle.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "seafront_pool_rake", "Rock Pool Rake", "Draws the weed back so the pool shows. It always shows its own face.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "seafront_pier_rod", "Pier Rod", "A rod that has leaned on the same rail all summer. It leans a little as you hold it.", null, INTELLIGENCE, 20);

		kit.charm("seafront_ticket_stub", "Ticket Stub", Items.PAPER, "Valid for one ride on a pier that has no ride.",
			"While you are at full health you have 60 more Strength.", player -> {
				if (player.getHealth() >= player.getMaxHealth()) {
					act.buff(player, "seafront_stub", 2, STRENGTH, 60);
				}
			}, HEALTH, 20, STRENGTH, 10);
		kit.charm("seafront_wet_towel", "Wet Towel", Items.CARPET.white(), "Folded and still dripping. It was handed over by somebody who did not look up.",
			"While you are under half health you mend 1% of your health every three seconds.", player -> {
				if (player.getHealth() < player.getMaxHealth() * 0.5 && Acts.every(player, "seafront_towel", 3)) {
					Acts.heal(player, 0.01);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.food("seafront_chips", "Paper of Chips", Items.BAKED_POTATO, "Hot, salty and wrapped in the day before yesterday. Nobody has sold them for years.", "Eat",
			"Heals 30% of your health and gives 50 more Strength for 20 seconds.", 25, player -> {
				Acts.heal(player, 0.3);
				act.buff(player, "seafront_chips", 20, STRENGTH, 50);
			}, "minecraft:potato", 1, "minecraft:paper", 1);
		kit.food("seafront_flask_tea", "Flask of Tea", Items.HONEY_BOTTLE, "Very sweet and still hot. The flask says it holds a pint and has never held less.", "Drink",
			"Heals 12% of your health and gives 70 more Intelligence and 25 more Speed for 30 seconds.", 40, player -> {
				Acts.heal(player, 0.12);
				act.buff(player, "seafront_tea", 30, INTELLIGENCE, 70, SPEED, 25);
			}, "minecraft:glass_bottle", 1, "minecraft:dried_kelp", 2);
		kit.odd("seafront_hand_mirror", "Hand Mirror", Items.GLASS_PANE, "Whoever is in it is a moment late and the right way up.",
			Kit.click("Right Way Up", 50, 30, "Everything within seven blocks is thrown high and cut for 100. It comes down on its head.", player -> {
				ServerLevel level = player.level();
				Vec3 at = player.position();
				Gear.nearby(level, at, 7, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 100);
					if (!Gear.resistsControl(each)) {
						each.setDeltaMovement(0, 1.2, 0);
						each.needsSync = true;
					}
				});
				Sfx.circle(level, at.add(0, 0.3, 0), 7, ParticleTypes.END_ROD, 40);
				Acts.sound(player, "block.glass.break", 1.2, 1.5);
			}));

		creatures(kit);
		site("seafront_guest_house", "The Guest House", 4, "seafront_bather", "seafront_bather", "seafront_sitter");
		site("seafront_shelter", "The Shelter", 3, "seafront_sitter", "seafront_sitter", "seafront_bather");
		site("seafront_clock_tower", "The Clock Tower", 2, "seafront_bather", "seafront_sitter", "seafront_bather");
		site("seafront_gull", "The Gull", 2, "seafront_sitter", "seafront_bather", "seafront_sitter");
		// Subject site, thin point and post: written as structures. seafront_the_reflection, seafront_drop_hole, seafront_post.
		kit.loot("seafront_guest_house", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("seafront_chips", 1, 3, 0.6), Loot.rare("seafront_ticket_stub", 0.02));
		kit.loot("seafront_shelter", Loot.drop("minecraft:glass_bottle", 2, 6, 0.7), Loot.drop("seafront_flask_tea", 1, 2, 0.5), Loot.rare("seafront_wet_towel", 0.02));
		kit.loot("seafront_clock_tower", Loot.drop("minecraft:iron_nugget", 3, 9, 0.7), Loot.drop("seafront_flask_tea", 1, 2, 0.4), Loot.rare("seafront_hand_mirror", 0.02));
		kit.loot("seafront_gull", Loot.drop("minecraft:feather", 4, 12, 0.7), Loot.drop("seafront_chips", 2, 5, 0.8), Loot.rare("seafront_ticket_stub", 0.02));
		kit.loot("seafront_pier_end", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("seafront_flask_tea", 2, 4, 0.8));
		kit.loot("seafront_the_reflection", Loot.drop("seafront_hand_mirror", 1, 1, 1.0), Loot.drop("seafront_chips", 2, 4, 0.8));
		kit.loot("seafront_drop_hole", Loot.drop("minecraft:prismarine_shard", 3, 8, 0.7));
		kit.loot("seafront_post", Loot.drop("seafront_chips", 2, 4, 0.8), Loot.drop("seafront_flask_tea", 1, 3, 0.7));
	}

	private void creatures(Kit kit) {
		bather = kit.creature(MobType.define("seafront_bather", EntityTypes.ZOMBIE).name("Bather").hp(24).speed(0.9).every(80, mob -> {
			// It steps through the water of the place and comes out on the other side of you.
			if (mob.getTarget() instanceof ServerPlayer player && mob.getRandom().nextInt(2) == 0) {
				double gap = player.distanceTo(mob);
				if (gap > 4 && gap < 14) {
					ServerLevel level = (ServerLevel) mob.level();
					Vec3 spot = new Vec3(player.getX() * 2 - mob.getX(), player.getY(), player.getZ() * 2 - mob.getZ());
					BlockPos at = BlockPos.containing(spot);
					if (level.getBlockState(at).isAir() && level.getBlockState(at.above()).isAir() && !level.getBlockState(at.below()).isAir()) {
						Sfx.burst(level, mob.position().add(0, 1, 0), ParticleTypes.SPLASH, 12, 0.3);
						mob.teleportTo(spot.x, spot.y, spot.z);
						Sfx.burst(level, spot.add(0, 1, 0), ParticleTypes.SPLASH, 12, 0.3);
						Acts.sound(mob, "entity.generic.splash", 1.0, 1.3);
					}
				}
			}
		}), Look.suit("seafront_bather").withHead());
		sitter = kit.creature(MobType.define("seafront_sitter", EntityTypes.ZOMBIE).name("Sitter").hp(32).speed(0.7).every(70, mob -> {
			// It waits with its frame open. Come close and it folds.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 49) {
				Vec3 at = mob.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 3, 26, 0xE6C03A).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 3) {
						Acts.effect(player, MobEffects.SLOWNESS, 2.5, 5);
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.07).knockback(0));
					}
				});
				Acts.sound(mob, "block.wool.hit", 1.2, 0.6);
			}
		}), Look.suit("seafront_sitter").withHead());
		MobType warden = kit.creature(MobType.define("seafront_warden", EntityTypes.VINDICATOR).name("Beach Warden").hp(46).speed(1.0).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:iron_shovel").every(90, mob -> {
				// The sea goes out under your feet and takes you with it, toward him.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 36 && player.distanceToSqr(mob) < 400) {
					Vec3 at = mob.position();
					Telegraph.ring((ServerLevel) mob.level(), at, 3, 20, 36, DEEP).onFire(() -> {
						double gap = player.position().distanceTo(at);
						if (player.isAlive() && gap >= 3 && gap <= 20) {
							Vec3 in = at.subtract(player.position());
							player.setDeltaMovement(in.normalize().scale(1.1).add(0, 0.3, 0));
							player.needsSync = true;
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.05).knockback(0));
						}
					});
					Acts.sound(mob, "entity.guardian.attack", 1.2, 0.7);
				}
			}), Look.suit("seafront_warden").withHead());
		local(bather, 6);
		local(sitter, 4);
		hunter(warden);
		body = kit.creature(CopyBoss.body("seafront_lifeguard", "The Lifeguard", EntityTypes.ZOMBIE, 3.2), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new TheLifeguard(this, level, centre, participants);
	}

	/**
	 * The Lifeguard: long limbed, in a high chair at the end of the pier, watching the sky through binoculars. The whistle calls
	 * everybody out of the water and then the fall flips: they rise, drift and come down on rings that were marked while they were
	 * up. Rings, a flag lane and an undertow that drags the room in to the chair fill the rest. Low on health the town sends bathers
	 * and then chairs.
	 */
	private static final class TheLifeguard extends CopyBoss {
		TheLifeguard(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("seafront_hand_mirror", 0.06), rare("seafront_wet_towel", 0.06));
			basicAttack(pct(10), 1.7);
			move(whistle(), 1.6, 18);
			move(undertow(), 1.8, 16);
			move(circles("Ring Buoys", FOAM, 3.0, 13, null, target -> {
				List<Vec3> spots = round(target.position(), 5, 5.0, boss().getRandom().nextDouble() * 6);
				spots.add(target.position());
				return spots;
			}), 1.4, 9);
			move(lanes("Red Flag", FLAG, 2.2, 14, target -> {
				Vec3 from = boss().position();
				Vec3 way = com.civilcraft.slayer.Kit.flat(target.position().subtract(from));
				return List.of(from, from.add(way.scale(30)), from, from.add(way.yRot(0.4f).scale(30)), from, from.add(way.yRot(-0.4f).scale(30)));
			}), 1.4, 8);
			move(lastOrders().fromPhase(2), 2.0, 22);
			phase(0.6, () -> {
				say("&7The whistle goes again. Everybody is called out of the water. There is no water.");
				call(bather, 2, 9);
			});
			phase(0.3, () -> {
				say("&7The chairs on the pier open one after another. Nobody sat in them.");
				call(sitter, 2, 9);
			});
		}

		/** Everybody is called out of the water: lifted off the deck, set down again on rings that were marked while they were up. */
		private Move whistle() {
			return Move.of("Whistle", (fight, target, windup) -> {
				Acts.sound(boss(), "block.note_block.flute", 3, 1.9);
				for (Vec3 at : everyone()) {
					Telegraph mark = Telegraph.circle(level(), at, 3.0, windup, FOAM);
					fight.mark(mark, () -> {
						List<ServerPlayer> lifted = fight.hit(mark, pct(8), 0, at);
						lifted.forEach(p -> Acts.effect(p, MobEffects.LEVITATION, 2, 2));
						fight.after(40, () -> lifted.forEach(p -> {
							if (!p.isAlive()) {
								return;
							}
							Acts.effect(p, MobEffects.SLOW_FALLING, 4, 1);
							Vec3 down = new Vec3(p.getX(), at.y, p.getZ());
							Telegraph land = Telegraph.circle(level(), down, 3.2, 40, DEEP);
							fight.mark(land, () -> {
								fight.hit(land, pct(18), 0.8, down);
								Sfx.burst(level(), down.add(0, 0.5, 0), ParticleTypes.SPLASH, 40, 0.8);
							});
						}));
					});
				}
			});
		}

		/** A great ring pulls everybody in to the chair and then the ground under the chair goes off. Being close is the problem. */
		private Move undertow() {
			return Move.of("Undertow", (fight, target, windup) -> {
				Vec3 at = boss().position();
				Telegraph pull = Telegraph.circle(level(), at, 24, windup, DEEP);
				Acts.sound(boss(), "entity.generic.splash", 3, 0.5);
				fight.mark(pull, () -> {
					for (ServerPlayer p : fight.present()) {
						Vec3 in = at.subtract(p.position());
						if (in.lengthSqr() > 4 && in.lengthSqr() < 576) {
							p.setDeltaMovement(in.normalize().scale(1.4).add(0, 0.3, 0));
							p.needsSync = true;
						}
					}
					Telegraph slam = Telegraph.circle(level(), at, 6.5, 30, FLAG);
					fight.mark(slam, () -> {
						fight.hit(slam, pct(24), 1.0, at);
						Acts.sound(boss(), "block.anvil.land", 3, 0.5);
					});
				});
			});
		}

		/** Three bands go out one behind the other with dry deck between them. */
		private Move lastOrders() {
			return Move.of("Last Orders", (fight, target, windup) -> {
				Vec3 at = boss().position();
				double[][] bands = {{3, 9}, {12, 18}, {21, 28}};
				for (int i = 0; i < bands.length; i++) {
					Telegraph mark = Telegraph.ring(level(), at, bands[i][0], bands[i][1], windup + i * 16, FOAM);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(16), 0.8, at);
						Acts.sound(boss(), "entity.generic.splash", 2, 0.6);
					});
				}
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState white = Blk.of("white_concrete"), red = Blk.of("red_concrete"), iron = Blk.of("light_gray_concrete"), skin = Blk.of("orange_terracotta"),
				hat = Blk.of("yellow_concrete"), dark = Blk.of("black_concrete"), cord = Blk.of("yellow_terracotta"), lens = Blk.of("light_blue_stained_glass"), shirt = Blk.of("cyan_concrete");
			Body guard = Body.on(boss())
				.block(white, -1.5, 2.6, -1.5, 0.5f, 5.2f, 0.5f).block(white, 1.5, 2.6, -1.5, 0.5f, 5.2f, 0.5f)
				.block(white, -1.5, 2.6, 1.5, 0.5f, 5.2f, 0.5f).block(white, 1.5, 2.6, 1.5, 0.5f, 5.2f, 0.5f)
				.block(red, 0, 3.2, -1.5, 3.5f, 0.35f, 0.35f).block(red, 0, 3.2, 1.5, 3.5f, 0.35f, 0.35f).block(red, -1.5, 3.2, 0, 0.35f, 0.35f, 3.5f).block(red, 1.5, 3.2, 0, 0.35f, 0.35f, 3.5f)
				.block(white, 0, 5.4, 0, 3.6f, 0.5f, 3.6f).block(white, 0, 7.4, -1.7, 3.6f, 3.6f, 0.4f).block(red, 0, 7.4, -1.8, 3.6f, 0.5f, 0.3f)
				.block(shirt, 0, 8.9, -0.2, 2.0f, 3.4f, 1.2f).block(white, 0, 9.4, -0.2, 2.1f, 0.4f, 1.3f)
				.block(skin, -0.7, 7.3, 0.9, 0.7f, 3.6f, 0.7f).block(skin, 0.7, 7.3, 0.9, 0.7f, 3.6f, 0.7f).block(skin, -0.7, 5.9, 2.5, 0.7f, 0.7f, 3.2f).block(skin, 0.7, 5.9, 2.5, 0.7f, 0.7f, 3.2f)
				.block(skin, -1.3, 10.1, 0.5, 0.6f, 0.6f, 2.9f).block(skin, 1.3, 10.1, 0.5, 0.6f, 0.6f, 2.9f).block(skin, -1.3, 11.4, 1.9, 0.6f, 2.6f, 0.6f).block(skin, 1.3, 11.4, 1.9, 0.6f, 2.6f, 0.6f)
				.block(skin, 0, 11.4, 0.1, 1.5f, 1.5f, 1.5f).block(hat, 0, 12.35, 0.1, 2.9f, 0.2f, 2.9f).block(hat, 0, 12.7, 0.1, 1.7f, 0.5f, 1.7f)
				.block(dark, -0.45, 12.8, 1.9, 0.8f, 0.8f, 1.2f).block(dark, 0.45, 12.8, 1.9, 0.8f, 0.8f, 1.2f).block(lens, -0.45, 12.8, 2.55, 0.6f, 0.6f, 0.1f).block(lens, 0.45, 12.8, 2.55, 0.6f, 0.6f, 0.1f)
				.block(cord, 0, 10.2, 0.8, 0.12f, 1.6f, 0.12f).block(iron, 0, 9.4, 0.9, 0.4f, 0.4f, 0.5f);
			guard.start();
			onCleanup(guard::stop);
		}
	}
}
