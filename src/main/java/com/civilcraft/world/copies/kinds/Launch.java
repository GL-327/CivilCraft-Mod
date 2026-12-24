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
import com.civilcraft.world.copies.land.Dresser;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import com.civilcraft.world.copies.piece.LaunchPad;
import com.civilcraft.world.copies.piece.SetPiece;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Copy A12, The Launch. Subject: one pass for the viewing stand on launch day. Marsh, scrub and lagoon on a sandy cape with the sea to
 * the north and a river to the south, always the last minutes before sunrise. A rocket 240 high stands on its pad with a red tower
 * beside it, a crawler road runs 3,000 blocks to the hall it was built in and a stand of empty seats looks at it across the water.
 * The one thing only this copy does is the count: it runs from ten, holds at one while the tanks vent, and a frost lies on the
 * marsh for a minute. Ore shows through the frost, the lagoons freeze and fish lie on the ice.
 */
public final class Launch extends Copy {
	private static final String[] PARTS = {"salt_marsh", "scrub_flats", "lagoon_shore", "sand_cape"};
	private static final String[] WORDS = {"", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"};
	private static final int PASS_BLUE = 0x2F5FA8;
	private static final int VAPOUR = 0xDCEBF5;
	private static final int AMBER = 0xFFB347;
	/** Stand x, stand z, pad x, pad z and the ground's height, from the land that was made last. */
	private static final int[] SITE = new int[5];
	private static final Map<UUID, Long> TOLD = new HashMap<>();
	private static final Map<UUID, Integer> CLAMPS = new HashMap<>();
	private static Acts acts;
	private static MobType spectator;
	private static MobType technician;
	private static MobType body;

	public Launch() {
		super(Letter.A, 12, "The Launch", 0xF0A070);
	}

	@Override
	public String subject() {
		return "one pass for the viewing stand on launch day, kept in a desk drawer in the first copy and never used";
	}

	@Override
	public String arrival() {
		return "Reading: cool. Somebody is counting a long way off.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:launch_shellrock", "cc:launch_marl", "cc:launch_dune");
	}

	@Override
	public String bossPlace() {
		return "launch_firing_room";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Cape(seed);
	}

	/**
	 * Once a second for each person. The count goes out over the loudspeakers, the tanks vent at one, a frost lies for a minute and
	 * burns off, and the printed map of the pass shows a dotted line to the stand. Small wrong things: every bird lifts at one, the
	 * camera at the press deck clicks by itself and somebody in the empty stand claps slowly three times.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		if (SITE[4] == 0) {
			return;
		}
		long now = level.getGameTime();
		int phase = LaunchPad.phase(now);
		long into = Math.floorMod(now, (long) LaunchPad.CYCLE);
		Vec3 here = player.position();
		if (phase == 0 && into % 160 < 20) {
			int n = LaunchPad.number(now);
			Txt.actionBar(player, "&7The loudspeakers: &f" + WORDS[n] + (n == 1 ? "." : "..."));
			Acts.sound(level, here.add(0, 4, 0), "block.note_block.chime", 0.5, 0.6 + 0.05 * (10 - n));
		}
		if (phase == 1 && into < LaunchPad.COUNTING + 20) {
			Txt.actionBar(player, "&bOne. Holding. The tanks are venting.");
			Acts.sound(level, here, "block.fire.extinguish", 1.6, 0.5);
			birds(player, level);
		}
		if (phase == 2 && into < LaunchPad.VENT + 20) {
			freeze(player, level);
		}
		if (phase == 1 || phase == 2) {
			drift(player, level, phase == 1 ? 26 : 12, phase == 1 ? ParticleTypes.CLOUD : ParticleTypes.SNOWFLAKE);
		}
		if (phase == 2) {
			stain(player, level);
			fish(player, level);
		}
		if (phase == 3) {
			drift(player, level, 6, ParticleTypes.END_ROD);
		}
		dots(player, level);
		int roll = level.getRandom().nextInt(300);
		BlockPos camera = new BlockPos(SITE[0] - 220, SITE[4] + 4, SITE[1] + 16);
		if (roll < 4 && camera.distSqr(player.blockPosition()) < 90 * 90) {
			Vec3 at = Vec3.atCenterOf(camera.above(10));
			Acts.sound(level, at, "ui.button.click", 1.6, 1.9);
			Sfx.burst(level, at, ParticleTypes.END_ROD, 6, 0.05);
		} else if (roll < 6 && Math.hypot(here.x - SITE[0], here.z - (SITE[1] + 60)) < 220) {
			Vec3 seat = new Vec3(SITE[0] + level.getRandom().nextInt(80) - 40, SITE[4] + 16, SITE[1] + 56);
			for (int i = 0; i < 3; i++) {
				Tasks.later(i * 24, () -> Acts.sound(level, seat, "item.armor.equip_leather", 1.4, 1.6));
			}
		}
		if (Math.hypot(here.x - SITE[0], here.z - (SITE[1] + 50)) < 6 && here.y > SITE[4] + 6) {
			Long last = TOLD.get(player.getUUID());
			if (last == null || now - last > 1200) {
				TOLD.put(player.getUUID(), now);
				Txt.actionBar(player, "&7A pass lies on the seat. Admit one. The date on it is today.");
			}
		}
	}

	/** Every bird on the cape goes up at once and comes down again. */
	private static void birds(ServerPlayer player, ServerLevel level) {
		Vec3 here = player.position();
		for (int i = 0; i < 6; i++) {
			Vec3 at = here.add(level.getRandom().nextInt(40) - 20, 0.5, level.getRandom().nextInt(40) - 20);
			Sfx.burst(level, at, ParticleTypes.WHITE_ASH, 30, 0.3);
			Acts.sound(level, at, "entity.parrot.fly", 1.3, 0.7 + 0.1 * i);
		}
		Tasks.later(70, () -> Acts.sound(level, here, "entity.bat.takeoff", 0.8, 0.6));
	}

	/** Water at the surface near somebody turns to ice that goes by itself in a while. */
	private static void freeze(ServerPlayer player, ServerLevel level) {
		BlockPos at = player.blockPosition();
		BlockPos.MutableBlockPos spot = new BlockPos.MutableBlockPos();
		BlockState ice = Blocks.FROSTED_ICE.defaultBlockState();
		for (int dx = -24; dx <= 24; dx++) {
			for (int dz = -24; dz <= 24; dz++) {
				int x = at.getX() + dx, z = at.getZ() + dz;
				spot.set(x, level.getHeight(Heightmap.Types.WORLD_SURFACE, x, z) - 1, z);
				if (level.getBlockState(spot).is(Blocks.WATER) && level.getBlockState(spot).getFluidState().isSource()) {
					level.setBlock(spot, ice, 2);
				}
			}
		}
	}

	private static void drift(ServerPlayer player, ServerLevel level, int bursts, net.minecraft.core.particles.ParticleOptions kind) {
		Vec3 here = player.position();
		for (int i = 0; i < bursts; i++) {
			Vec3 at = here.add(level.getRandom().nextInt(33) - 16, 0.3 + level.getRandom().nextInt(4), level.getRandom().nextInt(33) - 16);
			Sfx.burst(level, at, kind, 4, 0.04);
		}
	}

	/** Ore in the ground under the frost shows through it as a stain on the surface above. */
	private static void stain(ServerPlayer player, ServerLevel level) {
		BlockPos at = player.blockPosition();
		BlockPos.MutableBlockPos spot = new BlockPos.MutableBlockPos();
		int shown = 0;
		for (int dx = -12; dx <= 12 && shown < 14; dx++) {
			for (int dz = -12; dz <= 12 && shown < 14; dz++) {
				for (int dy = -14; dy <= 2; dy++) {
					spot.set(at.getX() + dx, at.getY() + dy, at.getZ() + dz);
					String id = BuiltInRegistries.BLOCK.getKey(level.getBlockState(spot).getBlock()).getPath();
					if (!id.startsWith("launch_") || !id.endsWith("_ore")) {
						continue;
					}
					int colour = id.contains("gantrite") ? 0xC24A38 : id.contains("tankfrost") ? 0x8FDCFF : id.contains("marshgold") ? 0xE8C040 : 0xF4F4F0;
					double top = level.getHeight(Heightmap.Types.WORLD_SURFACE, spot.getX(), spot.getZ()) + 0.08;
					level.sendParticles(player, new DustParticleOptions(colour, 1.6f), false, true, spot.getX() + 0.5, top, spot.getZ() + 0.5, 3, 0.3, 0, 0.3, 0);
					shown++;
					break;
				}
			}
		}
	}

	/** Fish lie on the ice of the lagoons for anybody to pick up. */
	private static void fish(ServerPlayer player, ServerLevel level) {
		if (level.getRandom().nextInt(5) != 0) {
			return;
		}
		BlockPos at = player.blockPosition();
		if (!level.getEntitiesOfClass(ItemEntity.class, new AABB(at).inflate(20)).isEmpty() && level.getEntitiesOfClass(ItemEntity.class, new AABB(at).inflate(20)).size() > 5) {
			return;
		}
		for (int tries = 0; tries < 12; tries++) {
			int x = at.getX() + level.getRandom().nextInt(41) - 20, z = at.getZ() + level.getRandom().nextInt(41) - 20;
			BlockPos spot = new BlockPos(x, level.getHeight(Heightmap.Types.WORLD_SURFACE, x, z) - 1, z);
			if (level.getBlockState(spot).is(Blocks.FROSTED_ICE)) {
				ItemStack catches = new ItemStack(level.getRandom().nextBoolean() ? Items.COD : Items.SALMON);
				level.addFreshEntity(new ItemEntity(level, x + 0.5, spot.getY() + 1.1, z + 0.5, catches));
				return;
			}
		}
	}

	/** The pass's map: a dotted line in its blue on the ground ahead, from wherever somebody stands to the stand. */
	private static void dots(ServerPlayer player, ServerLevel level) {
		Vec3 here = player.position();
		double dx = SITE[0] - here.x, dz = SITE[1] + 40 - here.z, d = Math.hypot(dx, dz);
		if (d < 30) {
			return;
		}
		for (int i = 3; i < 22; i++) {
			double x = here.x + dx / d * i * 2, z = here.z + dz / d * i * 2;
			double y = level.getHeight(Heightmap.Types.WORLD_SURFACE, (int) Math.floor(x), (int) Math.floor(z)) + 0.1;
			level.sendParticles(player, new DustParticleOptions(PASS_BLUE, 1.5f), false, true, x, y, z, 1, 0, 0, 0, 0);
		}
	}

	/**
	 * The cape. Salt marsh and scrub in cells 260 across, lagoon shore round the lagoon and the river, and sand along the coast. The
	 * sea lies north of the pad. The ground is level for a long way round the three pieces and comes back to the land's own over 64.
	 */
	private static final class Cape extends Land {
		private static final int BASE = 44;
		private static final int SEA = 43;
		private final BlockState bed = b("bedrock"), shell = b("cc:launch_shellrock"), marl = b("cc:launch_marl"), dune = b("cc:launch_dune"), water = b("water"),
			grass = b("grass_block"), dirt = b("dirt"), sand = b("sand"), tuft = b("short_grass"), fern = b("fern"), fence = b("spruce_fence"), palm = b("jungle_log[axis=y]"),
			fronds = b("jungle_leaves[persistent=true]"), mangrove = b("mangrove_log[axis=y]"), mangroveLeaves = b("mangrove_leaves[persistent=true]"),
			gator = b("green_terracotta"), eye = b("black_concrete"), iron = b("iron_bars"), horn = b("black_concrete");
		private final LaunchPad.Places at;
		private final SetPiece pad;
		private final SetPiece road;
		private final SetPiece stand;

		Cape(long seed) {
			super(seed);
			at = LaunchPad.places(seed);
			LaunchPad.Palette palette = new LaunchPad.Palette(b("cc:launch_pad"), dune);
			pad = LaunchPad.pad(at, BASE, palette);
			road = LaunchPad.crawlerway(at, BASE, palette);
			stand = LaunchPad.stand(at, BASE, palette);
			SITE[0] = at.standX();
			SITE[1] = at.standZ();
			SITE[2] = at.padX();
			SITE[3] = at.padZ();
			SITE[4] = BASE;
		}

		@Override
		public int seaLevel() {
			return SEA + 1;
		}

		@Override
		public List<SetPiece> pieces() {
			return List.of(pad, road, stand);
		}

		private double coastZ(int x) {
			return at.padZ() - 520 + 90 * Noise.at(seed ^ 21, x, 0, 400);
		}

		private double lagoonQ(int x, int z) {
			return Math.hypot((x - at.lagoonX()) / 900.0, (z - at.lagoonZ()) / 380.0) + 0.07 * Noise.at(seed ^ 31, x, z, 140);
		}

		private double riverDistance(int x, int z) {
			return Math.abs(z - (at.standZ() + 950 + 130 * Math.sin(x / 480.0 + (seed & 7))));
		}

		private int kind(int x, int z) {
			if (z - coastZ(x) < 330) {
				return 3;
			}
			if (lagoonQ(x, z) < 1.2 || riverDistance(x, z) < 140) {
				return 2;
			}
			return (int) (Noise.cell(seed ^ 1, x, z, 260).roll(1) * 2);
		}

		/** The land's own height before the pieces are set on it. */
		private int own(int x, int z) {
			Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 260);
			double blend = Noise.step(2, 50, cell.edge());
			double h = BASE + 0.8 + 0.8 * Noise.layers(seed ^ 7, x, z, 160, 3) + (cell.roll(1) >= 0.5 ? 2.5 + 2.5 * Noise.layers(seed ^ 8, x, z, 40, 2) : 0) * blend;
			double inland = z - coastZ(x);
			h += (3 + 4 * Noise.ridge(seed ^ 9, x, z, 70)) * (1 - Noise.step(60, 340, inland));
			h = Noise.mix(h, SEA - 24, Noise.step(25, -110, inland));
			double lagoon = 1 - Noise.step(0.62, 0.98, lagoonQ(x, z)), river = 1 - Noise.step(8, 72, riverDistance(x, z));
			double pool = 0.5 * Noise.step(0.58, 0.78, Noise.at(seed ^ 5, x, z, 60));
			double w = Math.max(Math.max(lagoon, river), pool);
			h = Noise.mix(h, SEA - 3 - 6 * Math.max(lagoon, river), w);
			return (int) Math.round(h);
		}

		@Override
		public int surface(int x, int z) {
			return pad.surface(x, z, road.surface(x, z, stand.surface(x, z, own(x, z))));
		}

		@Override
		public int biome(int x, int z) {
			return kind(x, z);
		}

		@Override
		public void column(Column c) {
			int top = own(c.x, c.z), kind = kind(c.x, c.z);
			c.set(c.minY, bed);
			c.fill(c.minY + 1, top - 4, shell);
			boolean wet = top < SEA;
			BlockState skin = wet ? (kind == 3 ? dune : marl) : kind == 3 ? dune : kind == 1 ? grass : marl;
			BlockState under = kind == 3 ? sand : kind == 1 && !wet ? dirt : marl;
			c.fill(top - 3, top - 1, under);
			c.set(top, skin);
			if (wet) {
				c.fill(top + 1, SEA, water);
			}
		}

		@Override
		public void dress(Dresser d) {
			d.scatter(2.2, 0, (x, y, z) -> d.patch(x, y, z, 6, 16, tuft));
			d.scatter(0.8, 0, (x, y, z) -> d.patch(x, y, z, 5, 8, fern));
			d.scatter(0.03, 0, (x, y, z) -> {
				d.post(x, y, z, 3, fence);
				d.set(x, y + 3, z, b("lantern"));
			});
			d.scatter(0.5, 1, (x, y, z) -> {
				int height = d.range(4, 7);
				d.post(x, y, z, height, palm);
				d.blob(x, y + height, z, 3.0, 1.2, 3.0, 0.4, true, fronds);
			});
			d.scatter(1.6, 1, (x, y, z) -> d.patch(x, y, z, 6, 12, tuft));
			d.scatter(0.25, 2, (x, y, z) -> d.tree(x, y, z, 3, 2.6, mangrove, mangroveLeaves));
			d.scatter(1.5, 2, (x, y, z) -> d.patch(x, y, z, 5, 12, tuft));
			d.scatter(0.03, 2, (x, y, z) -> {
				d.blob(x, y, z, 3.6, 0.9, 1.1, 0.1, false, gator);
				d.set(x + 2, y + 1, z, eye);
				d.set(x + 2, y + 1, z + 1, eye);
			});
			d.scatter(0.9, 3, (x, y, z) -> d.patch(x, y, z, 5, 6, tuft));
			for (int biome = 0; biome < 4; biome++) {
				d.scatter(0.012, biome, (x, y, z) -> {
					d.post(x, y, z, 10, iron);
					d.blob(x, y + 10, z, 1.2, 0.9, 1.2, 0.0, false, horn);
				});
			}
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("launch_pad", "Pad Concrete", 3.0, 0, "Poured in one piece and cured by a sun that has not moved. The paint on it is not quite dry.");
		kit.block("launch_marl", "Marsh Marl", 0.8, 0, "Grey mud that was a seabed. It holds a footprint and keeps it.");
		kit.block("launch_shellrock", "Shellrock", 1.6, 0, "Limestone made of small shells pressed together. The shells are all from the same morning.");
		kit.block("launch_dune", "Cape Sand", 0.6, 0, "Pale sand blown up the cape. Every ripple in it points at the sea.");
		kit.ore("launch_gantrite", "Gantrite", 0, 0, 42, 0, Items.RAW_COPPER, "Red brown steel grown in the rock like a lattice. It rings when you tap it and it keeps ringing.");
		kit.ore("launch_tankfrost", "Tankfrost", 1, -30, 38, 0, Items.PRISMARINE_CRYSTALS, "A white crust that does not melt in the hand. It is the cold from inside a tank, kept.");
		kit.ore("launch_marshgold", "Marshgold", 2, -64, 30, 1, Items.RAW_GOLD, "Gold in the reeds, in thin yellow threads. The herons stand in it and do not mind.");
		kit.ore("launch_crawlerstone", "Crawlerstone", 3, -64, 10, 3, Items.QUARTZ, "White stone from the road bed, crushed by something heavy that went past very slowly.");
		kit.part("launch_clock_face", "Clock Face", Items.CLOCK, "The face of the clock at the stand. It reads one. It has read one for as long as there has been a clock.");

		kit.armour("launch_flight", "Pad Suit", new String[] {"Bowl Helmet", "Ribbed Suit", "Stripe Leggings", "Pad Boots"}, 0xE8ECF0, 1.0,
				"A white suit ribbed down the chest with blue stripes along the arms. The bowl on the head has a gold visor that you cannot see through from outside. A hose runs from the chest to a pack on the back and a pass hangs on a lanyard over the heart.", HEALTH, 40, DEFENSE, 20)
			.two("Pressurised. +45 Defense and +15 Health.", DEFENSE, 45, HEALTH, 15)
			.four("Vent: when you are hit and have not been for ten seconds the suit vents. Everything within six blocks is slowed hard for two seconds and cut for 150. Standing still mends 2% of your health every five seconds.", STRENGTH, 30)
			.always(player -> {
				if (player.getDeltaMovement().horizontalDistanceSqr() < 0.0004 && Acts.every(player, "launch_flight_still", 5)) {
					Acts.heal(player, 0.02);
				}
			})
			.on(1, Kit.onHurt("Vent", 10, "With the whole set worn, a hit after ten quiet seconds vents the suit. Everything within six blocks is slowed hard for two seconds and cut for 150.", (player, attacker) -> {
				if (Gear.setForm(player, "launch_flight") <= 0) {
					return;
				}
				Vec3 at = player.position();
				Gear.nearby(player.level(), at, 6, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 150);
					if (!Gear.resistsControl(each)) {
						Gear.slow(each, 90, 40);
					}
				});
				Sfx.circle(player.level(), at.add(0, 0.3, 0), 6, ParticleTypes.CLOUD, 40);
				Acts.sound(player, "block.fire.extinguish", 1.4, 0.6);
			})).make();

		kit.gear("launch_swing_arm", "Swing Arm", ItemKind.SWORD, true, "A walkway that swings out from a tower to a thing that is about to leave. It swings out every time and there is never anything there to meet it.",
			List.of(Kit.click("Swing Out", 60, 9, "The arm swings out fourteen blocks by five. Everything it crosses is cut for 240 and thrown to the side.", player -> {
				Vec3 from = player.position();
				act.lance(player, 0xC24A38, 14, 5, 240).forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Vec3 side = each.position().subtract(from);
						Vec3 out = new Vec3(-side.z, 0, side.x).normalize();
						each.setDeltaMovement(out.x * 0.9, 0.25, out.z * 0.9);
						each.needsSync = true;
					}
				});
				Acts.sound(player, "item.trident.throw", 1.2, 0.5);
			})), DAMAGE, 205, STRENGTH, 80, CRIT_DAMAGE, 40, SPEED, 8);
		kit.gear("launch_flare_gun", "Flare Gun", ItemKind.BOW, false, "Orange, short and loud. It was kept in a locker for the day something went wrong. Nothing did.",
			List.of(Kit.swing("Flare", 40, 6, "A flare goes up and comes down where you look, within twenty six blocks. After a moment the ground there, four blocks wide, takes 260 and everything in it glows for five seconds.", player -> {
				Vec3 at = Acts.aim(player, 26);
				act.blast(player, at, AMBER, 4, 20, 260, hit -> hit.forEach(each -> Acts.effect(each, MobEffects.GLOWING, 5, 0)));
				Sfx.line(player.level(), player.getEyePosition(), at.add(0, 12, 0), ParticleTypes.FLAME, 1.0);
				Acts.sound(player, "entity.firework_rocket.launch", 1.2, 1.0);
			})), DAMAGE, 170, STRENGTH, 70, CRIT_CHANCE, 15, CRIT_DAMAGE, 60);
		kit.gear("launch_hold_down_clamp", "Hold-Down Clamp", ItemKind.AXE, false, "One of four that held the rocket to the pad. The release was never fired. It holds on out of habit.",
			List.of(Kit.onHit("Hold Down", 0, "Every fourth hit clamps the target. It is slowed hard for three seconds and cut for 220.", (player, target) -> {
				int n = CLAMPS.merge(player.getUUID(), 1, Integer::sum);
				if (n >= 4) {
					CLAMPS.put(player.getUUID(), 0);
					act.strike(player, target, 220);
					if (!Gear.resistsControl(target)) {
						Gear.slow(target, 90, 60);
					}
					Acts.sound(player, "block.iron_door.close", 1.2, 0.6);
				}
			})), DAMAGE, 200, STRENGTH, 90, DEFENSE, 20);
		kit.gear("launch_lightning_rod", "Lightning Rod", ItemKind.SPEAR, false, "A tall steel mast with a point on it. It has never been struck, which is the point.",
			List.of(Kit.click("Ground It", 55, 8, "A bolt comes down where you look, within twenty four blocks. The ground there, three blocks wide, takes 330.", player -> {
				Vec3 at = Acts.aim(player, 24);
				act.blast(player, at, 0xBFE8FF, 3, 10, 330, hit -> {
					Sfx.line(player.level(), at.add(0, 18, 0), at, ParticleTypes.END_ROD, 0.6);
					Acts.sound(player.level(), at, "entity.lightning_bolt.thunder", 1.4, 1.4);
				});
			})), DAMAGE, 180, STRENGTH, 85, SPEED, 10);
		kit.gear("launch_loudspeaker", "Loudspeaker", ItemKind.STAFF, false, "A horn on a pole. It says the same few things in a calm voice. Hearing it makes you want to stand where it tells you.",
			List.of(Kit.click("Announce", 80, 14, "A cone of calm voice runs nine blocks. Everything in it is cut for two and a half times your hit and slowed for three seconds.", player -> {
				Acts.sweep(player, VAPOUR, 9, 55, 2.5, 1.0).forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Gear.slow(each, 60, 60);
					}
				});
				Acts.sound(player, "block.bell.use", 1.4, 0.7);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "launch_rivet_pick", "Rivet Pick", "The nose of a rivet gun on a steel handle. It sets a thing in the rock and the thing stays.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "launch_fire_axe", "Fire Axe", "Red, with a glass case it came out of. It has never been used on anything but the case.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "launch_trench_spade", "Trench Spade", "Short and square, for digging a flame trench a little deeper. It was always a little deeper.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "launch_reed_hook", "Reed Hook", "A curved blade for cutting reeds from the lagoon edge. The reeds grow back at once.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "launch_cane_pole", "Cane Pole", "A cane, a line and a cork. The herons watch you use it and do not offer advice.", null, INTELLIGENCE, 20);

		kit.charm("launch_lanyard", "Lanyard", Items.STRING, "A blue strap with a clip. The pass on it says admit one, and it has been admitted.",
			"While you stand still you have 90 more Defense.", player -> {
				if (player.getDeltaMovement().horizontalDistanceSqr() < 0.0004) {
					act.buff(player, "launch_lanyard", 1.5, DEFENSE, 90);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("launch_ear_defenders", "Ear Defenders", Items.LEATHER, "Orange muffs on a steel band. They shut out the count, but you can still feel it in your chest.",
			"While an enemy is within twelve blocks you have 30 more Defense and 30 more Strength.", player -> {
				if (!Gear.nearby(player.level(), player.position(), 12, Gear.enemies(player)).isEmpty()) {
					act.buff(player, "launch_defenders", 1.5, DEFENSE, 30, STRENGTH, 30);
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("launch_coffee", "Stand Coffee", Items.HONEY_BOTTLE, "A paper cup with a lid. The steam has been coming off it for some time.", "Drink",
			"Heals 10% of your health and gives 35 more Speed and 40 more Intelligence for 30 seconds.", 40, player -> {
				Acts.heal(player, 0.10);
				act.buff(player, "launch_coffee", 30, SPEED, 35, INTELLIGENCE, 40);
			}, "minecraft:paper", 1, "minecraft:cocoa_beans", 1);
		kit.food("launch_frost_pop", "Frost Pop", Items.COOKIE, "A pale blue lolly made from the frost on the tanks. It does not drip.", "Eat",
			"Heals 30% of your health and gives 50 more Defense for 20 seconds.", 25, player -> {
				Acts.heal(player, 0.30);
				act.buff(player, "launch_frost_pop", 20, DEFENSE, 50);
			}, "minecraft:packed_ice", 1, "minecraft:stick", 1);
		kit.odd("launch_checklist", "Checklist", Items.PAPER, "A clipboard with a long list on it. Every line is ticked except the last.",
			Kit.click("Go, No Go", 40, 30, "Everything within seven blocks is told no. It is held for three seconds and cut for 180, and you have 80 more Intelligence for six seconds.", player -> {
				Gear.nearby(player.level(), player.position(), 7, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 180);
					if (!Gear.resistsControl(each)) {
						Gear.slow(each, 95, 60);
					}
				});
				act.buff(player, "launch_checklist", 6, INTELLIGENCE, 80);
				Sfx.circle(player.level(), player.position().add(0, 0.3, 0), 7, ParticleTypes.CLOUD, 30);
				Acts.sound(player, "block.note_block.bass", 1.4, 0.5);
			}));

		creatures(kit);
		site("launch_blockhouse", "The Blockhouse", 4, "launch_technician", "launch_technician", "launch_spectator");
		site("launch_tank_farm", "The Tank Farm", 3, "launch_spectator", "launch_technician", "launch_technician");
		site("launch_gatehouse", "The Gate", 3, "launch_spectator", "launch_spectator", "launch_technician");
		site("launch_other_rocket", "The Other Rocket", 3, "launch_spectator", "launch_spectator", "launch_technician");
		kit.loot("launch_blockhouse", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("launch_coffee", 1, 3, 0.6), Loot.rare("launch_lanyard", 0.02));
		kit.loot("launch_tank_farm", Loot.drop("minecraft:packed_ice", 2, 6, 0.7), Loot.drop("launch_frost_pop", 1, 3, 0.6), Loot.rare("launch_ear_defenders", 0.02));
		kit.loot("launch_gatehouse", Loot.drop("minecraft:paper", 2, 6, 0.7), Loot.drop("launch_coffee", 1, 2, 0.6));
		kit.loot("launch_other_rocket", Loot.drop("minecraft:firework_rocket", 2, 6, 0.7), Loot.drop("launch_coffee", 1, 2, 0.5), Loot.drop("launch_frost_pop", 1, 2, 0.4), Loot.rare("launch_ear_defenders", 0.02));
		kit.loot("launch_firing_room", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("launch_coffee", 2, 4, 0.8));
	}

	private void creatures(Kit kit) {
		spectator = kit.creature(MobType.define("launch_spectator", EntityTypes.ZOMBIE).name("Spectator").hp(24).speed(0.8).every(100, mob -> {
			// It lifts a camera and takes a picture of whoever it is looking at. The flash is a line. Step off it.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 9 && player.distanceToSqr(mob) < 400) {
				Vec3 from = mob.position(), to = player.position();
				Telegraph.line((ServerLevel) mob.level(), from, to, 1.6, 30, 0xFFFFFF).onFire(() -> {
					if (player.isAlive() && near(from, to, player.position()) <= 1.4) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.05).knockback(0));
						Acts.effect(player, MobEffects.BLINDNESS, 1.5, 0);
					}
				});
				Acts.sound(mob, "block.amethyst_block.chime", 1.2, 1.8);
			}
		}), Look.suit("launch_spectator").withHead());
		technician = kit.creature(MobType.define("launch_technician", EntityTypes.HUSK).name("Technician").hp(20).speed(0.95).every(120, mob -> {
			// It vents a valve at its own feet. The white ring is the vapour. Stay out of it.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 100) {
				Vec3 at = mob.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 3.5, 30, VAPOUR).onFire(() -> {
					Sfx.circle((ServerLevel) mob.level(), at.add(0, 0.3, 0), 3.5, ParticleTypes.CLOUD, 24);
					if (player.isAlive() && player.position().distanceTo(at) <= 3.5) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.06).knockback(0.8));
					}
				});
				Acts.sound(mob, "block.fire.extinguish", 1.0, 0.8);
			}
		}), Look.suit("launch_technician").withHead());
		MobType officer = kit.creature(MobType.define("launch_range_officer", EntityTypes.VINDICATOR).name("Range Officer").hp(44).speed(1.0).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:red_banner").every(60, mob -> {
				// It waves a flag along a line to clear the area. Step off the line.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 16 && player.distanceToSqr(mob) < 400) {
					Vec3 from = mob.position(), to = player.position();
					Telegraph.line((ServerLevel) mob.level(), from, to, 2.0, 36, 0xD94A3A).onFire(() -> {
						if (player.isAlive() && near(from, to, player.position()) <= 1.6) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.09).knockback(0.9));
						}
					});
					Acts.sound(mob, "item.armor.equip_leather", 1.2, 0.8);
				}
			}), Look.suit("launch_range_officer").withHead());
		local(spectator, 6);
		local(technician, 4);
		hunter(officer);
		body = kit.creature(CopyBoss.body("launch_minus_one", "Minus One", EntityTypes.ZOMBIE, 2.4), null);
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
		return new MinusOne(this, level, centre, participants);
	}

	/**
	 * Minus One: the countdown clock come down off its post, a tall figure of lit numbers that always reads one. It is not angry. It
	 * does not want anybody near the rocket before the count is done. It counts, and at every count the vapour rolls off the tanks
	 * along lanes from the middle and pushes everyone back. At one the arms swing round the floor and then it holds for a few seconds
	 * and takes a great deal. In the second half the count goes to one and stays there and the floor is vented in rings.
	 */
	private static final class MinusOne extends CopyBoss {
		private long holdUntil;

		MinusOne(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("launch_lanyard", 0.06), rare("launch_ear_defenders", 0.06));
			basicAttack(pct(8), 1.8);
			move(count(), 1.5, 10);
			move(vapourRoll(), 1.6, 9);
			move(armSwing(), 1.8, 14);
			move(circles("Frost Drop", VAPOUR, 3.4, 12, null, target -> {
				List<Vec3> spots = new ArrayList<>(everyone());
				spots.addAll(round(target.position(), 3, 5.0, boss().getRandom().nextDouble() * 6));
				return spots;
			}), 1.4, 8);
			move(vent().fromPhase(2), 2.0, 16);
			phase(0.5, () -> {
				say("&bThe count has gone to one and stayed there. Everything is venting.");
				call(technician, 2, 10);
			});
			phase(0.25, () -> {
				say("&bSomebody in the empty stand claps. Once.");
				call(spectator, 2, 10);
			});
		}

		@Override
		protected double damageTakenScale() {
			return level().getGameTime() < holdUntil ? 1.7 : 0.55;
		}

		/** Ten down to one. A ring is marked under a player at every count and at one the whole floor is told to hold. */
		private Move count() {
			return Move.of("The Count", (fight, target, windup) -> {
				say("&fTen. Nine. Eight.");
				List<Vec3> spots = everyone();
				for (int i = 0; i < 4; i++) {
					Vec3 at = spots.isEmpty() ? centre() : spots.get(i % spots.size());
					Telegraph mark = Telegraph.circle(level(), at, 3.0, (int) windup + i * 14, PASS_BLUE);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(11), 0.6, at);
						Acts.sound(boss(), "block.note_block.chime", 2, 0.7);
					});
				}
			});
		}

		/** Vapour rolls off the tanks along six lanes from the middle and pushes everybody it catches back. */
		private Move vapourRoll() {
			return Move.of("Vapour Roll", (fight, target, windup) -> {
				Vec3 mid = boss().position();
				double turn = boss().getRandom().nextDouble() * Math.PI;
				for (int i = 0; i < 6; i++) {
					double a = turn + Math.PI * i / 3;
					Vec3 to = mid.add(Math.cos(a) * 26, 0, Math.sin(a) * 26);
					Telegraph mark = Telegraph.line(level(), mid, to, 4.0, (int) windup, VAPOUR);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(13), 2.0, mid);
						Sfx.line(level(), mid.add(0, 0.8, 0), to.add(0, 0.8, 0), ParticleTypes.CLOUD, 1.5);
					});
				}
				Acts.sound(boss(), "block.fire.extinguish", 3, 0.5);
			});
		}

		/** At one the arms swing: three lanes from the middle come round one after another, and then it holds. */
		private Move armSwing() {
			return Move.of("Arms Swing", (fight, target, windup) -> {
				say("&bOne.");
				Vec3 mid = boss().position();
				double turn = boss().getRandom().nextDouble() * Math.PI * 2;
				for (int i = 0; i < 3; i++) {
					double a = turn + i * 0.9;
					Vec3 to = mid.add(Math.cos(a) * 24, 0, Math.sin(a) * 24);
					Telegraph mark = Telegraph.line(level(), mid, to, 3.4, (int) windup + i * 16, 0xC24A38);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(16), 1.2, mid);
						Sfx.line(level(), mid.add(0, 0.8, 0), to.add(0, 0.8, 0), ParticleTypes.CRIT, 1.2);
					});
				}
				holdUntil = level().getGameTime() + (long) windup + 3 * 16 + 20 * 5;
				Acts.sound(boss(), "block.iron_door.open", 3, 0.5);
			});
		}

		/** The floor is vented in rings: the ground close to it and the ground well away are safe. */
		private Move vent() {
			return Move.of("Vent", (fight, target, windup) -> {
				Vec3 at = boss().position();
				for (int i = 0; i < 2; i++) {
					Telegraph mark = Telegraph.ring(level(), at, 3.5 + i * 9, 8 + i * 9, (int) windup + i * 20, VAPOUR);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(17), 1.0, at);
						Sfx.circle(level(), at.add(0, 0.3, 0), 8 + 9, ParticleTypes.CLOUD, 40);
					});
				}
				Acts.sound(boss(), "block.fire.extinguish", 3, 0.4);
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState frame = Blk.of("black_concrete"), lit = Blk.of("sea_lantern"), rim = Blk.of("red_concrete");
			Body clock = Body.on(boss())
				.block(frame, 0, 0.6, 0, 7f, 1.2f, 7f).block(rim, 0, 3.45, 0, 2.2f, 4.5f, 2.2f).block(frame, 0, 12.2, 0, 9f, 13f, 1.6f).block(rim, 0, 19.1, 0, 9.8f, 0.8f, 2.2f)
				.block(lit, -2.6, 12.0, -0.9, 3f, 1.0f, 0.4f).block(lit, 1.6, 12.9, -0.9, 1.5f, 9.4f, 0.4f).block(lit, 0.5, 16.8, -0.9, 2f, 1.2f, 0.4f).block(lit, -0.2, 15.6, -0.9, 1.4f, 1.2f, 0.4f)
				.block(lit, 2.6, 12.0, 0.9, 3f, 1.0f, 0.4f).block(lit, -1.6, 12.9, 0.9, 1.5f, 9.4f, 0.4f);
			clock.start();
			onCleanup(clock::stop);
		}
	}
}
