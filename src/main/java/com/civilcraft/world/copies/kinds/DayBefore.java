package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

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
import com.civilcraft.world.copies.piece.RomanTown;
import com.civilcraft.world.copies.piece.SetPiece;
import com.civilcraft.world.copies.piece.Strip;
import com.civilcraft.world.copies.piece.Rect;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy C12, The Day Before. Subject: one painted tile from the bath on the lowest deck of B-12. A town of 1,600 by 1,000 by a bay at noon
 * with a mountain behind it, inside a wall with seven gates. Streets on a grid with ruts and stepping stones, 24 plans of block and six
 * big buildings turned and recoloured, a forum with a temple, an amphitheatre and two theatres. A white grout line runs through all of
 * it. The one thing only this copy does is the tremors: every few minutes the ground shakes, loose tiles come off and behind each one
 * is something somebody hid. The longer somebody stays the stronger they are. Nothing else happens and the smoke stays a pine.
 */
public final class DayBefore extends Copy {
	private static final String[] PARTS = {"town_plain", "vineyard_slopes", "cypress_hills", "tile_shore"};
	private static final int BASE = 76;
	private static final int SEA = 63;
	private static final int TX = 1250;
	private static final int TZ = 40;
	private static final int MX = TX - 200;
	private static final int MZ = TZ - 1000;
	private static final Map<UUID, long[]> TREMORS = new HashMap<>();
	private static final Map<UUID, int[]> HITS = new HashMap<>();
	private static final Map<UUID, long[]> LAST = new HashMap<>();
	private static Acts acts;
	private static MobType bearer;
	private static MobType fresco;
	private static MobType cat;
	private static MobType dog;

	public DayBefore() {
		super(Letter.C, 12, "The Day Before", 0xC8A060);
	}

	@Override
	public String subject() {
		return "one painted tile from the bath on the lowest deck of B-12. A street, noon, the mountain behind";
	}

	@Override
	public String arrival() {
		return "Reading: warm. It is noon and has been for some time.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:dayb_clay", "cc:dayb_tuff", "cc:dayb_marble");
	}

	@Override
	public String bossPlace() {
		return "dayb_threshold";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Bay(seed);
	}

	/** On the road up from the quay, with the south gate and the town behind it ahead. */
	@Override
	public BlockPos arrivalHint() {
		return new BlockPos(TX - 384, BASE + 1, TZ + 530);
	}

	/**
	 * Once a second for each person. A tremor every three to six minutes, stronger the longer they stay, and a few small wrong
	 * things: a dog barks from every doorway, the whole town goes flat for a second.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		long now = level.getGameTime();
		long[] mine = TREMORS.computeIfAbsent(player.getUUID(), id -> new long[] {now, now + 2400 + level.getRandom().nextInt(2400), 0});
		Vec3 here = player.position();
		boolean inTown = Math.abs(here.x - TX) < RomanTown.A + 60 && Math.abs(here.z - TZ) < RomanTown.B + 60;
		if (inTown && now >= mine[1]) {
			int strength = 1 + (int) Math.min(4, (now - mine[0]) / 7200);
			mine[1] = now + 3600 + level.getRandom().nextInt(2400);
			mine[2]++;
			tremor(player, level, strength);
		}
		if (inTown) {
			RomanTown.furnish(level, player.blockPosition());
		}
		int roll = level.getRandom().nextInt(900);
		if (inTown && roll == 0) {
			for (int i = 0; i < 6; i++) {
				Vec3 at = here.add(level.getRandom().nextInt(41) - 20, 1, level.getRandom().nextInt(41) - 20);
				Acts.sound(level, at, "entity.wolf.ambient", 1.4, 0.8 + 0.1 * i);
			}
			Txt.actionBar(player, "&7A dog barks from every doorway. Then none of them do.");
		} else if (inTown && roll == 1) {
			Txt.title(player, "", "&7You are painted on it.", 5, 30, 10);
			Acts.effect(player, MobEffects.SLOWNESS, 1.5, 3);
		}
		if (inTown && Math.hypot(here.x - (TX + 4), here.z - TZ) < 5 && here.y > BASE && level.getRandom().nextInt(20) == 0) {
			Txt.actionBar(player, "&7A street in the tile. Noon. A mountain behind it, with a smoke like a pine.");
		}
		BlockPos oven = new BlockPos(TX + RomanTown.BAKERY_CI * RomanTown.PX + 4 + RomanTown.THIN[0], BASE + 1, TZ + RomanTown.BAKERY_CJ * RomanTown.PZ + 4 + RomanTown.THIN[2]);
		if (oven.distSqr(player.blockPosition()) < 100 && level.getRandom().nextInt(10) == 0) {
			Sfx.burst(level, Vec3.atCenterOf(oven), ParticleTypes.FLAME, 3, 0.02);
		}
	}

	/** The ground shakes and loose tiles come off. Each leaves a niche with what somebody hid in it. */
	private static void tremor(ServerPlayer player, ServerLevel level, int strength) {
		Acts.sound(player, "entity.generic.explode", 1.0, 0.4);
		Acts.sound(player, "block.anvil.land", 0.8, 0.5);
		Txt.actionBar(player, "&7The ground shakes" + (strength > 2 ? " hard" : "") + ". Tiles come loose.");
		Vec3 here = player.position();
		Sfx.burst(level, here.add(0, 1, 0), ParticleTypes.WHITE_ASH, 40 * strength, 3.0);
		BlockPos at = player.blockPosition();
		int radius = 16 + 6 * strength, most = 2 + 2 * strength, shaken = 0;
		BlockPos.MutableBlockPos spot = new BlockPos.MutableBlockPos();
		BlockState loose = Blk.of("cc:dayb_loose_tile");
		for (int dx = -radius; dx <= radius && shaken < most; dx++) {
			for (int dz = -radius; dz <= radius && shaken < most; dz++) {
				spot.set(at.getX() + dx, at.getY(), at.getZ() + dz);
				if (!level.isLoaded(spot)) {
					continue;
				}
				for (int dy = -4; dy <= 9 && shaken < most; dy++) {
					spot.set(at.getX() + dx, at.getY() + dy, at.getZ() + dz);
					if (level.getBlockState(spot) == loose) {
						level.setBlock(spot, Blocks.AIR.defaultBlockState(), 3);
						Sfx.burst(level, Vec3.atCenterOf(spot), ParticleTypes.CLOUD, 6, 0.05);
						hidden(level, spot.immutable());
						shaken++;
					}
				}
			}
		}
	}

	/** Coins, ore, a lamp or a ring, picked from where the niche is. */
	private static void hidden(ServerLevel level, BlockPos at) {
		int pick = Math.floorMod((int) Noise.hash(77, at.getX(), at.getZ(), at.getY()), 20);
		var stack = pick < 8 ? new net.minecraft.world.item.ItemStack(Items.GOLD_NUGGET, 3 + pick) : pick < 13 ? CustomItems.stack("raw_dayb_tesserite", 1 + pick % 3)
			: pick < 17 ? new net.minecraft.world.item.ItemStack(Items.LANTERN) : CustomItems.stack("dayb_signet", 1);
		if (stack == null || stack.isEmpty()) {
			stack = new net.minecraft.world.item.ItemStack(Items.GOLD_NUGGET, 4);
		}
		level.addFreshEntity(new ItemEntity(level, at.getX() + 0.5, at.getY() + 0.3, at.getZ() + 0.5, stack));
	}

	/**
	 * The bay. The town stands on a low shelf at {@link #BASE} with the sea to the south and a mountain north of it, 300 high, with a
	 * pine of smoke that stands straight up from its crater. Ground is glazed, with a white grout line every 40 blocks each way.
	 */
	private static final class Bay extends Land {
		private final BlockState bed = b("bedrock"), clay = b("cc:dayb_clay"), tuff = b("cc:dayb_tuff"), glaze = b("cc:dayb_glaze"), grout = b("cc:dayb_grout"), marble = b("cc:dayb_marble"),
			sand = b("sand"), water = b("water"), paving = b("cc:dayb_paving"), flag = b("smooth_stone"), lamp = b("lantern"), cypLog = b("spruce_log[axis=y]"),
			cypLeaves = b("spruce_leaves[persistent=true]"), oakLog = b("oak_log[axis=y]"), olive = b("azalea_leaves[persistent=true]"), vineBlk = b("jungle_leaves[persistent=true]"),
			fence = b("spruce_fence"), tuft = b("short_grass"), smokeA = b("white_concrete"), smokeB = b("light_gray_concrete"), smokeC = b("gray_concrete"), poppy = b("poppy");
		private final SetPiece town;
		private final SetPiece road;
		private final SetPiece seaRoad;
		private final SetPiece quay;
		private final SetPiece mole;
		private final SetPiece moleB;

		Bay(long seed) {
			super(seed);
			RomanTown.Palette palette = new RomanTown.Palette(paving, grout, b("cc:dayb_loose_tile"), glaze);
			town = RomanTown.town(TX, TZ, BASE, palette);
			road = SetPiece.at("dayb_road", (TX - RomanTown.A) / 2, TZ, BASE).apron(40)
				.add(new Strip(0, TZ, TX - RomanTown.A - 8, TZ, 8).section((c, at) -> {
					c.set(at.base, Math.abs(at.v - 4) < 0.6 ? flag : paving);
					c.fill(at.base + 1, at.base + 3, Blocks.AIR.defaultBlockState());
					if (Math.floorMod((int) at.u, 22) == 5 && (at.v < 0.6 || at.v > 7.4)) {
						c.fill(at.base + 1, at.base + 3, b("tuff_brick_wall"));
						c.set(at.base + 4, lamp);
					}
					if (Math.floorMod((int) at.u, 70) < 2 && Math.floorMod((int) at.v, 2) == 0) {
						c.set(at.base + 1, b("quartz_slab[type=bottom]"));
					}
				}).reaches(1, 6)).build();
			seaRoad = SetPiece.at("dayb_sea_road", TX - 384, TZ + 500, BASE).apron(40)
				.add(new Strip(TX - 384, TZ + 440, TX - 384, TZ + 566, 8).section((c, at) -> {
					c.set(at.base, Math.abs(at.v - 4) < 0.6 ? flag : paving);
					c.fill(at.base + 1, at.base + 3, Blocks.AIR.defaultBlockState());
				}).reaches(1, 4)).build();
			quay = SetPiece.at("dayb_quay", TX - 384, TZ + 640, SEA + 3).apron(32)
				.add(new Rect(TX - 384, TZ + 640, 96, 18).section((c, at) -> {
					c.fill(at.base - 6, at.base - 1, tuff);
					c.set(at.base, Math.floorMod((int) at.u / 4 + (int) at.v / 4, 2) == 0 ? flag : paving);
					c.fill(at.base + 1, at.base + 3, Blocks.AIR.defaultBlockState());
					if (Math.floorMod((int) at.u, 12) == 6 && (at.v < 1 || at.v > 16)) {
						c.fill(at.base + 1, at.base + 2, b("spruce_fence"));
						c.set(at.base + 3, lamp);
					}
					if (Math.floorMod((int) at.u, 12) == 2 && at.v >= 16) {
						c.set(at.base + 1, b("spruce_fence"));
					}
				}).reaches(6, 6)).build();
			mole = SetPiece.at("dayb_mole", TX - 440, TZ + 720, SEA + 3).apron(32).add(moleStrip(TX - 436, TZ + 640, TX - 436, TZ + 800)).build();
			moleB = SetPiece.at("dayb_mole_b", TX - 330, TZ + 720, SEA + 3).apron(32).add(moleStrip(TX - 332, TZ + 640, TX - 332, TZ + 780)).build();
		}

		private Strip moleStrip(int fx, int fz, int tx, int tz) {
			return (Strip) new Strip(fx, fz, tx, tz, 7).section((c, at) -> {
				c.fill(at.base - 12, at.base - 1, tuff);
				c.set(at.base, Math.floorMod((int) at.u / 3, 2) == 0 ? flag : paving);
				c.fill(at.base + 1, at.base + 3, Blocks.AIR.defaultBlockState());
				if (at.v < 1 || at.v > 6) {
					c.set(at.base + 1, b("tuff_brick_wall"));
				}
				if (Math.floorMod((int) at.u, 14) == 7 && (at.v < 1 || at.v > 6)) {
					c.set(at.base + 2, b("tuff_brick_wall"));
					c.set(at.base + 3, lamp);
				}
			}).reaches(12, 5);
		}

		@Override
		public int seaLevel() {
			return SEA + 1;
		}

		@Override
		public List<SetPiece> pieces() {
			return List.of(town, road, seaRoad, quay, mole, moleB);
		}

		private double mountain(int x, int z) {
			double r = Math.hypot(x - MX, z - MZ);
			double h = 300 * Math.pow(Math.max(0, 1 - r / 700.0), 1.4);
			h += 24 * Noise.at(seed ^ 3, x, z, 120) * Noise.step(0, 200, h) * Noise.step(700, 400, r);
			if (r < 30) {
				h -= 34 * (1 - r / 30);
			}
			return h;
		}

		/** The land's own height before the pieces are set on it. */
		private int own(int x, int z) {
			double lz = z - TZ;
			double h = BASE + 2 * Noise.layers(seed ^ 5, x, z, 90, 2) + 3 * Noise.ridge(seed ^ 6, x, z, 140) * Noise.step(120, 600, Math.hypot(x - TX, z - TZ));
			h += mountain(x, z);
			h = Noise.mix(h, SEA + 3, Noise.step(560, 640, lz));
			h = Noise.mix(h, SEA - 22, Noise.step(660, 760, lz));
			double bay = Noise.step(1500, 1000, Math.abs(x - (TX - 380)));
			h = Noise.mix(h, SEA - 22, Noise.step(560, 610, lz) * bay * 0.0);
			return (int) Math.round(h);
		}

		@Override
		public int surface(int x, int z) {
			int own = own(x, z);
			for (SetPiece piece : pieces()) {
				own = piece.surface(x, z, own);
			}
			return own;
		}

		@Override
		public int biome(int x, int z) {
			double lz = z - TZ;
			if (lz > 540) {
				return 3;
			}
			if (mountain(x, z) > 40) {
				return 2;
			}
			if (Math.abs(x - TX) < RomanTown.A + 40 && Math.abs(lz) < RomanTown.B + 40) {
				return 0;
			}
			return 1;
		}

		@Override
		public void column(Column c) {
			int top = own(c.x, c.z);
			double m = mountain(c.x, c.z);
			boolean shore = top <= SEA + 3, wet = top < SEA;
			c.set(c.minY, bed);
			c.fill(c.minY + 1, top - 20, marble);
			c.fill(top - 19, top - 4, m > 20 ? tuff : clay);
			c.fill(top - 3, top - 1, shore ? sand : m > 20 ? tuff : clay);
			BlockState skin = shore ? sand : m > 160 ? tuff : glaze;
			c.set(top, skin);
			if (wet) {
				c.fill(top + 1, SEA, water);
			}
			boolean line = Math.floorMod(c.x, 40) == 0 || Math.floorMod(c.z, 40) == 0;
			if (line && !shore && top > SEA + 1) {
				c.set(top, grout);
			} else if (!shore && Noise.at(seed ^ 11, c.x, c.z, 9) > 0.78 && Noise.at(seed ^ 12, c.x, c.z, 3) > 0.7) {
				c.set(top, grout);
			}
			// the smoke: a trunk from the crater and a flat crown, white at the heart and grey at the edges
			double r = Math.hypot(c.x - MX, c.z - MZ);
			if (r < 90) {
				int from = (int) Math.round(mountain(MX, MZ)) + BASE + 4, crown = 424;
				if (r < 9 + 3 * Noise.at(seed ^ 14, c.x, c.z, 5)) {
					for (int y = from; y < crown; y++) {
						c.set(y, smokeFor(c.x, y, c.z, r));
					}
				}
				double flat = 1 - r / 82.0;
				if (flat > 0) {
					int thick = (int) Math.round(22 * Math.sqrt(flat) * (0.8 + 0.4 * Noise.at(seed ^ 15, c.x, c.z, 14)));
					for (int y = crown - thick / 3; y < crown + thick; y++) {
						c.set(y, smokeFor(c.x, y, c.z, r));
					}
				}
			}
		}

		private BlockState smokeFor(int x, int y, int z, double r) {
			double n = Noise.at(seed ^ 16, x, y, z, 7);
			return n > 0.62 ? smokeC : n > 0.34 || r > 60 ? smokeB : smokeA;
		}

		@Override
		public void dress(Dresser d) {
			d.scatter(0.6, 1, (x, y, z) -> d.patch(x, y, z, 5, 8, tuft));
			d.scatter(0.12, 1, (x, y, z) -> {
				int h = d.range(3, 5);
				d.post(x, y, z, h, oakLog);
				d.blob(x, y + h, z, 2.6, 1.6, 2.6, 0.3, true, olive);
			});
			d.scatter(0.5, 1, (x, y, z) -> {
				for (int i = 0; i < 6; i++) {
					d.set(x + i, y + 1, z, i % 3 == 0 ? fence : vineBlk);
					if (i % 3 != 0) {
						d.set(x + i, y + 2, z, vineBlk);
					}
				}
			});
			d.scatter(0.5, 2, (x, y, z) -> {
				int h = d.range(7, 12);
				d.post(x, y, z, h, cypLog);
				d.blob(x, y + h, z, 1.4, 3.6, 1.4, 0.2, true, cypLeaves);
			});
			d.scatter(0.7, 3, (x, y, z) -> d.patch(x, y, z, 4, 5, tuft));
			d.scatter(0.2, 0, (x, y, z) -> d.patch(x, y, z, 5, 5, poppy));
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("dayb_glaze", "Glazed Ground", 1.4, 0, "Brown glaze over clay, with the square pattern of a tile pressed in. It is warm and nothing grows quite through it.");
		kit.block("dayb_clay", "Tile Clay", 0.9, 0, "Red clay that was never fired. It remembers the shape of whatever was pressed in it.");
		kit.block("dayb_tuff", "Cinder Tuff", 1.5, 0, "Grey stone from the mountain, soft and pitted. It gives off a little warmth on a cool morning.");
		kit.block("dayb_marble", "Bath Marble", 2.0, 0, "White stone with grey veins, cut from the deep layer. It is always cool to the touch, even at noon.");
		kit.block("dayb_grout", "Grout", 1.0, 0, "White paste between tiles, set hard. It runs in a straight line through everything in this place and does not care what it crosses.");
		kit.block("dayb_paving", "Street Paving", 2.5, 0, "Dark irregular stones fitted so close a knife will not go between them. Wheels have worn two grooves in them.");
		kit.block("dayb_loose_tile", "Loose Tile", 0.5, 0, "A tile that is not quite set. There is a gap behind it.");
		kit.ore("dayb_tesserite", "Tesserite", 0, 0, 90, 0, Items.BRICK, "Red stone cut in small cubes, as if it had been made for a floor and had never got there.");
		kit.ore("dayb_grout_silver", "Grout Silver", 1, -30, 70, 0, Items.IRON_NUGGET, "A white metal that grows in thin lines in the tuff, the way grout does between tiles.");
		kit.ore("dayb_glazeline_copper", "Glazeline Copper", 2, -64, 50, 1, Items.RAW_COPPER, "Copper with a blue green glaze on it that was there before anybody had fired it.");
		kit.ore("dayb_noon_gold", "Noon Gold", 3, -64, 20, 3, Items.RAW_GOLD, "Gold in a star shape in the white marble. It is warmest at noon, which it always is.");
		kit.part("dayb_noon_tile", "Noon Tile", Items.BRICK, "A small painted tile. It shows a street at noon with a mountain behind it. The smoke over the mountain is a pine and has not moved.");

		kit.armour("dayb_mosaic", "Mosaic Plate", new String[] {"Glazed Helm", "Tesserae Breastplate", "Grout Greaves", "Wave Boots"}, 0xB8402E, 1.0,
				"Small square tiles in red, ochre and black, laid with white grout between every piece. The helmet is glazed red with a crest painted in stripes. One shoulder carries a great curved plate and the other is bare. The hem hangs in tabs, long on one side and short on the other. A border of blue waves runs round every edge.", HEALTH, 40, DEFENSE, 20)
			.two("Glazed. +45 Defense and +15 Health.", DEFENSE, 45, HEALTH, 15)
			.four("Break the Pattern: when you are hit and have not been for ten seconds, tiles fly off the plate. Everything within five blocks is cut for 200 and you have 80 more Defense for four seconds. While you sprint you mend 1% of your health every five seconds.", STRENGTH, 30)
			.always(player -> {
				if (player.isSprinting() && Acts.every(player, "dayb_mosaic_sprint", 5)) {
					Acts.heal(player, 0.01);
				}
			})
			.on(1, Kit.onHurt("Break the Pattern", 10, "With the whole set worn, a hit after ten quiet seconds throws tiles off the plate. Everything within five blocks is cut for 200 and you have 80 more Defense for four seconds.", (player, attacker) -> {
				if (Gear.setForm(player, "dayb_mosaic") <= 0) {
					return;
				}
				Vec3 at = player.position();
				Gear.nearby(player.level(), at, 5, Gear.enemies(player)).forEach(each -> act.strike(player, each, 200));
				act.buff(player, "dayb_mosaic", 4, DEFENSE, 80);
				Sfx.circle(player.level(), at.add(0, 0.3, 0), 5, ParticleTypes.CRIT, 40);
				Acts.sound(player, "block.anvil.land", 1.2, 1.4);
			})).make();

		kit.gear("dayb_gladius", "Mason's Gladius", ItemKind.SWORD, true, "A short broad blade made for cutting tile as much as anything. A line of small tiles runs down it. It cuts a straight line and cares about nothing else.",
			List.of(Kit.click("Cut to Fit", 40, 9, "A straight cut runs ten blocks by three. Everything on it is cut for 250.", player -> {
				act.lance(player, 0xF4F0E4, 10, 3, 250);
				Acts.sound(player, "item.trident.throw", 1.2, 1.4);
			})), DAMAGE, 205, STRENGTH, 80, CRIT_DAMAGE, 50, SPEED, 6);
		kit.gear("dayb_pilum", "Pilum", ItemKind.SPEAR, false, "A long shaft with a soft iron neck that bends on a shield and cannot be thrown back. Somebody tied a red cloth under the head so it could be told from the others.",
			List.of(Kit.click("Throw", 50, 8, "A pilum comes down where you look, within twenty two blocks. The ground there, three blocks wide, takes 300 and everything in it is slowed for two seconds.", player -> {
				Vec3 at = Acts.aim(player, 22);
				act.blast(player, at, 0xB8402E, 3, 10, 300, hit -> hit.forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Gear.slow(each, 70, 40);
					}
				}));
				Sfx.line(player.level(), player.getEyePosition(), at.add(0, 1, 0), ParticleTypes.CRIT, 1.0);
				Acts.sound(player, "item.trident.throw", 1.2, 0.8);
			})), DAMAGE, 185, STRENGTH, 85, SPEED, 10);
		kit.gear("dayb_fuller_mallet", "Fuller's Mallet", ItemKind.MACE, false, "A barrel of a wooden head on a long haft, for beating the dirt out of wet cloth. A piece of the cloth is still stuck to one face.",
			List.of(Kit.onHit("Beat Out", 0, "Every third hit beats the cloth out of them. They are cut for 240 and slowed hard for a second and a half.", (player, target) -> {
				int[] n = HITS.computeIfAbsent(player.getUUID(), id -> new int[1]);
				if (++n[0] >= 3) {
					n[0] = 0;
					act.strike(player, target, 240);
					if (!Gear.resistsControl(target)) {
						Gear.slow(target, 90, 30);
					}
					Acts.sound(player, "block.anvil.land", 1.0, 0.8);
				}
			})), DAMAGE, 200, STRENGTH, 90, DEFENSE, 20);
		kit.gear("dayb_stylus", "Stylus", ItemKind.DAGGER, false, "An iron point for writing on wax, with a flat end to rub the writing out. Whatever it was used to write has been rubbed out and written again.",
			List.of(Kit.onHit("Second Line", 0, "A hit on the enemy you hit last, within four seconds, is cut for 120 more.", (player, target) -> {
				long now = player.level().getGameTime();
				long[] last = LAST.computeIfAbsent(player.getUUID(), id -> new long[] {0, 0});
				if (last[0] == target.getId() && now - last[1] < 80) {
					act.strike(player, target, 120);
				}
				last[0] = target.getId();
				last[1] = now;
			})), DAMAGE, 150, STRENGTH, 60, CRIT_CHANCE, 25, CRIT_DAMAGE, 70, SPEED, 14);
		kit.gear("dayb_standard", "Cohort Standard", ItemKind.STAFF, false, "A tall pole with a painted cloth, a bronze hand on the top and a row of round discs. It tells the people at the back where the people at the front are.",
			List.of(Kit.click("Hold the Line", 80, 14, "You raise it and have 80 more Defense for six seconds. Everything within eight blocks is cut for two times your hit and slowed for two seconds.", player -> {
				act.buff(player, "dayb_standard", 6, DEFENSE, 80);
				Gear.nearby(player.level(), player.position(), 8, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 2.0 * 80);
					if (!Gear.resistsControl(each)) {
						Gear.slow(each, 60, 40);
					}
				});
				Sfx.circle(player.level(), player.position().add(0, 0.3, 0), 8, ParticleTypes.CRIT, 40);
				Acts.sound(player, "block.bell.use", 1.4, 0.6);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "dayb_quarry_pick", "Quarryman's Pick", "A pick with a straight head, for splitting stone along its grain. The grain in this place is square.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "dayb_cypress_axe", "Cypress Axe", "A broad axe for the dark trees on the hills. The wood it cuts smells of resin and is always dry.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "dayb_garden_spade", "Garden Spade", "A bronze spade for turning a bed between vines. The soil it turns is warm to the wrist.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "dayb_vine_hook", "Vine Hook", "A curved knife for pruning. The vines it cuts are full of grapes and take no notice.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "dayb_harbour_rod", "Harbour Rod", "A bamboo rod with a white line, for the end of a mole. The fish in the bay are all blue and all agreeable.", null, INTELLIGENCE, 20);

		kit.charm("dayb_bulla", "Bulla", Items.GOLD_NUGGET, "A round gold locket on a cord, stamped with a sun. Something was put in it to keep a child safe and has stayed in it.",
			"While you are sneaking you have 100 more Defense.", player -> {
				if (player.isShiftKeyDown()) {
					act.buff(player, "dayb_bulla", 1.5, DEFENSE, 100);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("dayb_signet", "Signet Ring", Items.GOLD_INGOT, "A gold ring with a red stone cut with a small dog. It was pressed into wax to say a thing was true.",
			"While you are sprinting you have 40 more Speed and 30 more Strength.", player -> {
				if (player.isSprinting()) {
					act.buff(player, "dayb_signet", 1.5, SPEED, 40, STRENGTH, 30);
				}
			}, HEALTH, 20, STRENGTH, 15);
		kit.food("dayb_loaf", "Oven Loaf", Items.BREAD, "A round loaf scored in eight, still warm. It came out of an oven that has not gone cold.", "Eat",
			"Heals 25% of your health and gives 35 more Speed for 20 seconds.", 25, player -> {
				Acts.heal(player, 0.25);
				act.buff(player, "dayb_loaf", 20, SPEED, 35);
			}, "minecraft:wheat", 3, "minecraft:honey_bottle", 1);
		kit.food("dayb_figs", "Honeyed Figs", Items.SWEET_BERRIES, "Three dark figs in honey on a leaf. Somebody was told not to eat them.", "Eat",
			"Heals 12% of your health and gives 50 more Strength for 30 seconds.", 40, player -> {
				Acts.heal(player, 0.12);
				act.buff(player, "dayb_figs", 30, STRENGTH, 50);
			}, "minecraft:sweet_berries", 2, "minecraft:honey_bottle", 1);
		kit.odd("dayb_oil_lamp", "Oil Lamp", Items.LANTERN, "A small clay lamp with a spout and a ring handle. The flame stands straight up, because there is no wind anywhere in this place.",
			Kit.click("Lamp Up", 60, 12, "Everything within eight blocks glows for six seconds and you have 60 more Speed for six seconds.", player -> {
				Gear.nearby(player.level(), player.position(), 8, Gear.enemies(player)).forEach(each -> Acts.effect(each, MobEffects.GLOWING, 6, 0));
				act.buff(player, "dayb_oil_lamp", 6, SPEED, 60);
				Sfx.circle(player.level(), player.position().add(0, 0.5, 0), 8, ParticleTypes.END_ROD, 30);
				Acts.sound(player, "block.bell.use", 0.8, 1.6);
			}));

		creatures(kit);
		site("dayb_villa", "The Villa", 4, "dayb_bearer", "dayb_bearer", "dayb_fresco");
		sunk("dayb_tombs", "The Street of Tombs", 3, 10, "dayb_fresco", "dayb_cat", "dayb_cat");
		site("dayb_press", "The Press", 3, "dayb_bearer", "dayb_cat", "dayb_fresco");
		kit.loot("dayb_villa", Loot.drop("minecraft:bread", 2, 6, 0.7), Loot.drop("dayb_figs", 1, 3, 0.5), Loot.rare("dayb_bulla", 0.02));
		kit.loot("dayb_tombs", Loot.drop("minecraft:gold_nugget", 3, 9, 0.7), Loot.drop("dayb_oil_lamp", 1, 1, 0.1), Loot.rare("dayb_signet", 0.02));
		kit.loot("dayb_press", Loot.drop("minecraft:sweet_berries", 3, 8, 0.7), Loot.drop("dayb_loaf", 1, 2, 0.4));
		kit.loot("dayb_threshold", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("dayb_loaf", 2, 4, 0.8));
		kit.loot("dayb_bakery", Loot.drop("dayb_loaf", 2, 6, 0.9));
		// What people of the town kept under their roofs.
		for (String plan : RomanTown.specs()) {
			if (plan.startsWith("dayb_ins_")) {
				kit.loot(plan, Loot.drop("minecraft:gold_nugget", 4, 12, 0.7), Loot.drop("dayb_figs", 1, 2, 0.4), Loot.drop("dayb_noon_tile", 1, 1, 0.08), Loot.drop("dayb_oil_lamp", 1, 1, 0.06),
					Loot.rare("dayb_signet", 0.02), Loot.rare("dayb_bulla", 0.02));
			}
		}
	}

	private void creatures(Kit kit) {
		bearer = kit.creature(MobType.define("dayb_bearer", EntityTypes.ZOMBIE).name("Water Bearer").hp(26).speed(0.8).every(110, mob -> {
			// It tips the amphora and the oil runs out at your feet. The ring is where it will lie. Step out.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 400 && player.distanceToSqr(mob) > 9) {
				Vec3 at = player.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 3.0, 30, 0xD8A040).onFire(() -> {
					Sfx.circle((ServerLevel) mob.level(), at.add(0, 0.2, 0), 3.0, ParticleTypes.FALLING_DRIPSTONE_WATER, 30);
					if (player.isAlive() && player.position().distanceTo(at) <= 3.0) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.05).knockback(0));
						Acts.effect(player, MobEffects.SLOWNESS, 2.5, 1);
					}
				});
				Acts.sound(mob, "block.bell.use", 0.8, 1.8);
			}
		}), Look.suit("dayb_bearer").withHead());
		fresco = kit.creature(MobType.define("dayb_fresco", EntityTypes.HUSK).name("Fresco").hp(22).speed(1.0).every(100, mob -> {
			// It steps flat along the wall at you. The red line is where it will have been. Step off.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 16 && player.distanceToSqr(mob) < 400) {
				Vec3 from = mob.position(), to = player.position();
				Telegraph.line((ServerLevel) mob.level(), from, to, 1.8, 28, 0xB8402E).onFire(() -> {
					if (player.isAlive() && near(from, to, player.position()) <= 1.5) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.06).knockback(0.5));
					}
				});
				Acts.sound(mob, "item.armor.equip_leather", 1.2, 1.5);
			}
		}), Look.suit("dayb_fresco").withHead());
		cat = kit.creature(MobType.define("dayb_cat", EntityTypes.CAT).name("Mosaic Cat").hp(18).speed(1.15).scale(1.3).hunts().every(90, mob -> {
			// It crouches and pounces where you stand. The ring is the spot.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 144) {
				Vec3 at = player.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 2.4, 22, 0x24232A).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 2.4) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.05).knockback(0.6));
					}
				});
				Acts.sound(mob, "entity.cat.hiss", 1.0, 0.9);
			}
		}), Look.cat("dayb_mosaic_cat"));
		MobType vigil = kit.creature(MobType.define("dayb_vigil", EntityTypes.VINDICATOR).name("Vigil").hp(44).speed(1.0).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:lantern").every(70, mob -> {
				// It swings its lantern pole along a line. The line is drawn first. Step off it.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 16 && player.distanceToSqr(mob) < 400) {
					Vec3 from = mob.position(), to = player.position();
					Telegraph.line((ServerLevel) mob.level(), from, to, 2.0, 34, 0xFFE0A0).onFire(() -> {
						if (player.isAlive() && near(from, to, player.position()) <= 1.6) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.09).knockback(0.9));
						}
					});
					Acts.sound(mob, "block.bell.use", 1.0, 1.0);
				}
			}), Look.suit("dayb_vigil").withHead());
		local(bearer, 6);
		local(fresco, 4);
		local(cat, 4);
		hunter(vigil);
		dog = kit.creature(CopyBoss.body("dayb_tile_dog", "The Tile Dog", EntityTypes.ZOMBIE, 2.4), null);
	}

	private static double near(Vec3 a, Vec3 b, Vec3 p) {
		Vec3 ab = b.subtract(a);
		double len = ab.lengthSqr();
		double t = len < 1.0E-6 ? 0 : Math.clamp(p.subtract(a).dot(ab) / len, 0, 1);
		return a.add(ab.scale(t)).distanceTo(p);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new TileDog(this, level, centre, participants);
	}

	/**
	 * The Tile Dog: the mosaic dog from a doorstep, chained, black on white tiles and the size of a horse. When it is hit tiles fly and
	 * it is smaller. Then it pulls tiles out of the walls and is whole again, unless somebody stands in the line it pulls along.
	 */
	private static final class TileDog extends CopyBoss {
		private Body shape;
		private int size = 3;

		TileDog(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, dog, level, centre, participants, rare("dayb_bulla", 0.06), rare("dayb_signet", 0.06));
			basicAttack(pct(8), 1.8);
			move(lunge(), 1.4, 8);
			move(pull(), 1.8, 14);
			move(sweep(), 1.6, 12);
			move(bark(), 1.8, 14);
			move(circles("Tile Burst", 0xB8402E, 3.4, 12, null, target -> {
				List<Vec3> spots = new ArrayList<>(everyone());
				spots.addAll(round(target.position(), 3, 5.0, boss().getRandom().nextDouble() * 6));
				return spots;
			}), 1.4, 9);
			phase(0.5, () -> {
				say("&7A dog barks from every doorway at once.");
				call(bearer, 2, 10);
			});
			phase(0.25, () -> {
				say("&7The tiles are coming out of the walls.");
				call(cat, 2, 10);
			});
		}

		@Override
		protected void onTick() {
			double fraction = boss().getHealth() / boss().getMaxHealth();
			int now = fraction > 0.66 ? 3 : fraction > 0.33 ? 2 : 1;
			if (now != size && shape != null) {
				size = now;
				Sfx.burst(level(), boss().position().add(0, 2, 0), ParticleTypes.CRIT, 40, 1.2);
				shape.stop();
				shape = build(0.5 + 0.25 * size);
				shape.start();
			}
		}

		private Move lunge() {
			return Move.of("Chain Lunge", (fight, target, windup) -> {
				Vec3 from = boss().position(), to = target.position();
				Vec3 dir = to.subtract(from).normalize();
				Vec3 end = from.add(dir.scale(16));
				Telegraph mark = Telegraph.line(level(), from, end, 3.2, (int) windup, 0xF2EEE2);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(15), 1.6, from);
					Sfx.line(level(), from.add(0, 0.8, 0), end.add(0, 0.8, 0), ParticleTypes.CRIT, 1.2);
				});
				Acts.sound(boss(), "entity.wolf.ambient", 2, 0.5);
			});
		}

		/** It pulls tiles out of the nearest wall to mend. A player standing in the line cuts it. */
		private Move pull() {
			return Move.of("Pull Tiles", (fight, target, windup) -> {
				Vec3 mid = centre(), at = boss().position();
				Vec3[] walls = {mid.add(0, 0, -24), mid.add(0, 0, 24), mid.add(-24, 0, 0), mid.add(24, 0, 0)};
				Vec3 wall = walls[0];
				for (Vec3 w : walls) {
					if (w.distanceToSqr(at) < wall.distanceToSqr(at)) {
						wall = w;
					}
				}
				Vec3 to = wall;
				say("&7Tiles slide out of the wall toward it.");
				Telegraph mark = Telegraph.line(level(), at, to, 2.4, (int) windup, 0xD8A040);
				fight.mark(mark, () -> {
					boolean cut = false;
					for (Vec3 p : everyone()) {
						if (near(at, to, p) <= 2.6) {
							cut = true;
						}
					}
					if (cut) {
						say("&aThe line is cut. The tiles fall where they are.");
						Sfx.line(level(), at.add(0, 1, 0), to.add(0, 1, 0), ParticleTypes.CRIT, 1.0);
					} else {
						boss().heal((float) (boss().getMaxHealth() * 0.07));
						Sfx.line(level(), to.add(0, 1, 0), at.add(0, 1, 0), ParticleTypes.END_ROD, 0.8);
						Acts.sound(boss(), "block.anvil.land", 2, 1.5);
					}
				});
			});
		}

		/** Three lanes across the floor, one after another. */
		private Move sweep() {
			return Move.of("Mosaic Sweep", (fight, target, windup) -> {
				Vec3 mid = centre();
				double turn = boss().getRandom().nextDouble() * Math.PI;
				for (int i = 0; i < 3; i++) {
					double off = (i - 1) * 9;
					Vec3 a = mid.add(Math.cos(turn) * -26 - Math.sin(turn) * off, 0, Math.sin(turn) * -26 + Math.cos(turn) * off);
					Vec3 b = mid.add(Math.cos(turn) * 26 - Math.sin(turn) * off, 0, Math.sin(turn) * 26 + Math.cos(turn) * off);
					Telegraph mark = Telegraph.line(level(), a, b, 4.0, (int) windup + i * 16, 0x24232A);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(14), 1.0, mid);
						Sfx.line(level(), a.add(0, 0.8, 0), b.add(0, 0.8, 0), ParticleTypes.WHITE_ASH, 1.2);
					});
				}
				Acts.sound(boss(), "block.anvil.land", 3, 0.5);
			});
		}

		/** The bark rings out from it: the ground close to it and the ground well away are safe. */
		private Move bark() {
			return Move.of("Bark", (fight, target, windup) -> {
				Vec3 at = boss().position();
				Telegraph mark = Telegraph.ring(level(), at, 4.5, 13, (int) windup, 0xF2EEE2);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(16), 1.4, at);
					Sfx.circle(level(), at.add(0, 0.3, 0), 13, ParticleTypes.CLOUD, 40);
				});
				Acts.sound(boss(), "entity.wolf.ambient", 3, 0.4);
			});
		}

		private Body build(double s) {
			BlockState black = Blk.of("black_concrete"), white = Blk.of("white_concrete"), red = Blk.of("red_concrete"), ochre = Blk.of("yellow_concrete"), lit = Blk.of("sea_lantern");
			return Body.on(boss())
				.block(black, 0, 2.6 * s, 0, (float) (2.6 * s), (float) (2.2 * s), (float) (5.2 * s)).block(white, 0, 3.75 * s, 0, (float) (2.7 * s), (float) (0.2 * s), (float) (5.3 * s))
				.block(red, 0, 2.6 * s, 0.9 * s, (float) (2.7 * s), (float) (2.3 * s), (float) (0.5 * s)).block(white, 0, 2.6 * s, -1.4 * s, (float) (2.7 * s), (float) (2.3 * s), (float) (0.4 * s))
				.block(black, 0, 3.7 * s, 3.3 * s, (float) (1.9 * s), (float) (1.8 * s), (float) (2.1 * s)).block(white, 0, 3.2 * s, 4.7 * s, (float) (1.0 * s), (float) (0.9 * s), (float) (1.3 * s))
				.block(black, -0.7 * s, 4.9 * s, 3.1 * s, (float) (0.5 * s), (float) (0.9 * s), (float) (0.6 * s)).block(black, 0.7 * s, 4.9 * s, 3.1 * s, (float) (0.5 * s), (float) (0.9 * s), (float) (0.6 * s))
				.block(ochre, -0.5 * s, 3.9 * s, 4.35 * s, (float) (0.3 * s), (float) (0.3 * s), (float) (0.2 * s)).block(ochre, 0.5 * s, 3.9 * s, 4.35 * s, (float) (0.3 * s), (float) (0.3 * s), (float) (0.2 * s))
				.block(red, 0, 3.0 * s, 2.4 * s, (float) (2.1 * s), (float) (0.5 * s), (float) (0.5 * s)).block(lit, 0, 2.3 * s, 2.6 * s, (float) (0.4 * s), (float) (0.5 * s), (float) (0.4 * s))
				.block(black, -0.95 * s, 1.0 * s, 1.9 * s, (float) (0.8 * s), (float) (2.0 * s), (float) (0.8 * s)).block(black, 0.95 * s, 1.0 * s, 1.9 * s, (float) (0.8 * s), (float) (2.0 * s), (float) (0.8 * s))
				.block(black, -0.95 * s, 1.0 * s, -1.9 * s, (float) (0.8 * s), (float) (2.0 * s), (float) (0.8 * s)).block(black, 0.95 * s, 1.0 * s, -1.9 * s, (float) (0.8 * s), (float) (2.0 * s), (float) (0.8 * s))
				.block(white, -0.95 * s, 0.15 * s, 1.9 * s, (float) (0.9 * s), (float) (0.3 * s), (float) (0.9 * s)).block(white, 0.95 * s, 0.15 * s, 1.9 * s, (float) (0.9 * s), (float) (0.3 * s), (float) (0.9 * s))
				.block(black, 0, 4.2 * s, -3.1 * s, (float) (0.6 * s), (float) (0.6 * s), (float) (2.0 * s)).block(white, 0, 4.9 * s, -3.8 * s, (float) (0.6 * s), (float) (1.0 * s), (float) (0.6 * s));
		}

		@Override
		protected void dress() {
			hideBody(boss());
			shape = build(1.0);
			shape.start();
			onCleanup(() -> shape.stop());
		}
	}
}
