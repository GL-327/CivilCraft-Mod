package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.data.JsonStore;
import com.civilcraft.core.text.Txt;
import com.civilcraft.gather.Gathering;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.ItemTags;
import com.civilcraft.items.Rarity;
import com.civilcraft.items.Source;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.items.relic.Relics;
import com.civilcraft.mobs.Loot;
import com.civilcraft.mobs.MobType;
import com.civilcraft.mobs.boss.Move;
import com.civilcraft.mobs.look.Look;
import com.civilcraft.slayer.Body;
import com.civilcraft.stats.Vitals;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Telegraph;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Copies;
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
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/**
 * Copy E1, Under the Bed. Subject: the space under the bed in D1 (the Nursery). You are toy size under a bed with no edge you can reach.
 * Slats and a sagging mattress are the sky, dust lies in drifts and lost things stand about at the size of buildings. One strip of
 * light from a door left open lies across the floor and never moves. The one thing only this copy does is to sort: lost things are
 * dug out of the dust and carried to the shelves at the post, one kind to a shelf, and a full shelf pays out for good.
 */
public final class UnderTheBed extends Copy {
	private static final String[] PARTS = {"dust_drifts", "marble_flats", "the_rows", "spring_fields"};
	private static final int BASE = 90;
	private static final int SLAT = 238;
	private static final int DOOR = 140;
	private static final int DUST = 0xB8A58A;
	private static final int TORCH = 0xFFD070;
	private static final int LABEL = 0xE8DCC0;
	private static final int PALE = 0xFFF0B8;

	/** What can be dug out of the dust, how many of one fill a shelf, which charm that shelf pays and how often it turns up. */
	private record Lost(String id, String name, int need, String charm, int weight) {
	}

	private static final List<Lost> LOST = List.of(new Lost("underbed_marble", "Marble", 6, "underbed_marble_charm", 35),
		new Lost("underbed_lost_sock", "Odd Sock", 2, "underbed_pair_charm", 15), new Lost("underbed_button", "Button", 8, "underbed_button_charm", 30),
		new Lost("underbed_coin", "Penny", 5, "underbed_coin_charm", 20));

	/** What each person has put on each shelf and which shelves have paid them a charm already. Kept between visits. */
	public static final class Ledger {
		public Map<String, Map<String, Integer>> held = new HashMap<>();
		public Map<String, List<String>> paid = new HashMap<>();
	}

	private static final JsonStore<Ledger> LEDGER = JsonStore.open("underbed_shelves.json", Ledger.class, Ledger::new);
	private static final Map<UUID, Vec3> LAST = new HashMap<>();
	private static final Map<UUID, Integer> STILL = new HashMap<>();
	private static final Map<UUID, Integer> SLIPS = new HashMap<>();
	private static final Map<UUID, Long> COOL = new HashMap<>();
	private static boolean armed;
	private static Block dustBlock;
	private static Block shelfBlock;
	private static Acts acts;
	private static MobType bunny;
	private static MobType stray;
	private static MobType tidier;
	private static MobType body;

	public UnderTheBed() {
		super(Letter.E, 1, "Under the Bed", 0xA88C5E);
	}

	@Override
	public String subject() {
		return "the space under the bed in D-1. Dust present";
	}

	@Override
	public String subjectPlace() {
		return "underbed_the_gap";
	}

	@Override
	public String thinPointPlace() {
		return "underbed_plug_hole";
	}

	@Override
	public String postPlace() {
		return "underbed_shoebox";
	}

	@Override
	public String arrival() {
		return "Reading: low. Everything is very large and it is very quiet. Somewhere a door has been left open a crack.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:underbed_dust", "cc:underbed_plank");
	}

	@Override
	public String bossPlace() {
		return "underbed_torch_floor";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Under(seed);
	}

	/**
	 * Wrong moments, one at a time and never closer than a minute or two. A hand hangs down over the edge of the sky with its fingers
	 * open and does not move. The whole sky sags as something on the mattress turns over. A marble rolls out of the dark, slows and stops
	 * at your feet as if somebody rolled it to you, and is yours if you pick it up.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		int roll = level.getRandom().nextInt(1000);
		long now = Tasks.tick();
		UUID id = player.getUUID();
		if (roll >= 5 || player.isSpectator() || now < COOL.getOrDefault(id, 0L)) {
			return;
		}
		COOL.put(id, now + 2400 + level.getRandom().nextInt(2400));
		switch (roll) {
			case 0 -> hand(player, level);
			case 1 -> sag(player, level);
			default -> marble(player, level);
		}
	}

	private static void hand(ServerPlayer player, ServerLevel level) {
		Vec3 way = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
		Vec3 at = player.position().add(way.scale(26));
		Scene scene = Scene.at(level, new Vec3(at.x, SLAT - 1.0, at.z)).budget(SceneVfx.Kind.COSMETIC, 8);
		BlockState skin = Blk.of("pink_terracotta");
		scene.add(Displays.block(skin, Xf.at(-3, -4, -2).scale(6f, 4f, 4f)));
		for (int i = 0; i < 4; i++) {
			float len = 10f + (i % 2 == 0 ? 3f : 0f) - (i == 3 ? 3f : 0f);
			scene.add(Displays.block(skin, Xf.at(-2.9 + i * 1.6, -4 - len, -1).scale(1.3f, len, 1.3f)));
		}
		scene.add(Displays.block(skin, Xf.at(3, -9, -0.6).scale(1.3f, 5f, 1.3f)));
		scene.lifetime(800).start();
		Acts.sound(level, at.add(0, -6, 0), "block.wool.fall", 1.0, 0.5);
	}

	private static void sag(ServerPlayer player, ServerLevel level) {
		Vec3 here = player.position();
		Vec3 up = new Vec3(here.x, SLAT - 3.0, here.z);
		Acts.sound(level, here.add(0, 8, 0), "block.wooden_trapdoor.close", 1.4, 0.5);
		Acts.sound(level, here.add(0, 8, 0), "block.wool.fall", 1.6, 0.4);
		for (int i = 0; i < 5; i++) {
			Tasks.later(i * 12, () -> Sfx.burst(level, up, ParticleTypes.WHITE_ASH, 90, 7.0));
		}
	}

	private static void marble(ServerPlayer player, ServerLevel level) {
		double a = level.getRandom().nextDouble() * Math.PI * 2;
		Vec3 end = player.position().add(Math.cos(a) * 2.4, 0.1, Math.sin(a) * 2.4);
		Vec3 start = player.position().add(Math.cos(a) * 46, 0.1, Math.sin(a) * 46);
		Scene scene = Scene.at(level, start).budget(SceneVfx.Kind.COSMETIC, 2);
		var ball = scene.add(Displays.block(Blk.of(new String[] {"light_blue_stained_glass", "orange_stained_glass", "lime_stained_glass", "magenta_stained_glass"}
			[level.getRandom().nextInt(4)]), Xf.identity().scale(1.1f)));
		scene.lifetime(900).start();
		Vec3 span = end.subtract(start);
		for (int i = 1; i <= 24; i++) {
			double t = 1 - Math.pow(1 - i / 24.0, 2.2);
			Vec3 rel = span.scale(t);
			Tasks.later(i * 4, () -> scene.tween(ball, Xf.at(rel.x, rel.y, rel.z).scale(1.1f), 4));
		}
		Acts.sound(level, start, "block.amethyst_block.step", 1.2, 0.6);
		Tasks.Handle[] poll = new Tasks.Handle[1];
		poll[0] = Tasks.every(10, () -> {
			if (player.isAlive() && player.level() == level && player.position().distanceTo(end) < 2.4 && Tasks.tick() > 0) {
				Gathering.give(player, CustomItems.stack("underbed_marble", 1));
				Txt.actionBar(player, "&7Somebody rolled you a marble.");
				Acts.sound(player, "block.amethyst_block.chime", 1.0, 1.2);
				scene.stop();
				poll[0].cancel();
			}
		});
		Tasks.later(860, () -> poll[0].cancel());
	}

	/**
	 * Four kinds of ground in cells about 230 blocks across, under a ceiling of bed slats and a mattress that sags between them. Dust
	 * drifts are dunes with a wind ripple, here and there a sock lying as a tent. Marble flats are bare boards with cracks between them.
	 * The rows are low boxes in long lines with a paper label on every lid. Spring fields are plain with giant coils stood in them that
	 * wind up like stairs. A strip of light from the door lies across the floor and never moves.
	 */
	private static final class Under extends Land {
		private static final int BOARD = 23;
		private final BlockState dust = b("cc:underbed_dust"), plank = b("cc:underbed_plank"), quilt = b("cc:underbed_quilt"), light = b("cc:underbed_light"), bed = b("bedrock"),
			air = b("air"), wood = b("dark_oak_planks"), wood2 = b("spruce_planks"), card = b("brown_terracotta"), card2 = b("terracotta"), paper = b("white_concrete"),
			iron = b("iron_block"), wool = b("light_gray_wool"), wool2 = b("white_wool"), cloth = b("cyan_wool"), glassA = b("light_blue_stained_glass"),
			glassB = b("orange_stained_glass"), glassC = b("lime_stained_glass"), glassD = b("magenta_stained_glass"), glassCore = b("white_wool"), coin = b("gold_block"),
			hair = b("black_wool"), pencil = b("yellow_terracotta"), lead = b("black_concrete"), rust = b("orange_terracotta"), fluff = b("light_gray_wool");
		private final BlockState[] marbles = {glassA, glassB, glassC, glassD};

		Under(long seed) {
			super(seed);
		}

		/** Everything one column needs to know about the ground there before any tent, leg or coil is set on it. */
		private final class Here {
			int kind;
			double h;
			boolean lid;
			boolean label;
			boolean crack;

			Here(int x, int z) {
				Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 230);
				kind = (int) (cell.roll(1) * 4);
				double blend = Noise.step(2, 46, cell.edge());
				double own;
				switch (kind) {
					case 0 -> own = BASE + 5 + 40 * Math.pow(Math.max(0, 0.5 + 0.5 * Noise.layers(seed ^ 11, x, z, 96, 3)), 1.5)
						+ 1.3 * Math.sin(x * 0.55 + z * 0.3 + 5 * Noise.at(seed ^ 12, x, z, 40));
					case 1 -> {
						own = BASE + (Noise.at(seed ^ 13, x, z, 18) > 0.5 ? 1 : 0);
						if (Math.floorMod(z, BOARD) < 2) {
							own = BASE - 10;
							crack = true;
						}
					}
					case 2 -> {
						int zz = Math.floorMod(z, 26), run = Math.floorDiv(x, 14);
						own = BASE;
						if (zz < 10) {
							own = BASE + 6 + (int) (Noise.unit(Noise.hash(seed ^ 14, run, Math.floorDiv(z, 26))) * 8);
							lid = true;
							int along = Math.floorMod(x, 14);
							if (along == 13) {
								own = BASE + 3;
								lid = false;
							}
							label = along >= 3 && along <= 9 && zz >= 3 && zz <= 6;
						}
					}
					default -> own = BASE + 14 * (0.5 + 0.5 * Noise.layers(seed ^ 15, x, z, 120, 2)) + 1.5 * Noise.at(seed ^ 16, x, z, 22);
				}
				h = Noise.mix(BASE, own, blend);
			}

			int top() {
				return (int) Math.round(h);
			}
		}

		@Override
		public int surface(int x, int z) {
			return new Here(x, z).top();
		}

		@Override
		public int biome(int x, int z) {
			return (int) (Noise.cell(seed ^ 1, x, z, 230).roll(1) * 4);
		}

		@Override
		public void column(Column c) {
			Here h = new Here(c.x, c.z);
			int top = h.top();
			c.set(c.minY, bed);
			c.fill(c.minY + 1, Math.min(top, BASE), plank);
			if (top > BASE) {
				c.fill(BASE + 1, top, h.kind == 1 ? plank : h.kind == 2 ? card : dust);
			}
			switch (h.kind) {
				case 1 -> c.set(top, h.crack ? dust : plank);
				case 2 -> c.set(top, h.label ? paper : h.lid ? card2 : top > BASE ? card : plank);
				default -> c.set(top, dust);
			}
			if (c.z >= DOOR && c.z <= DOOR + 3) {
				c.set(top, light);
			}
			tent(c, h, top);
			coil(c, h, top);
			leg(c, top);
			ceiling(c);
		}

		/** A sock that has been left lying about: a striped shell with its mouth open to one side and the floor still there inside it. */
		private void tent(Column c, Here h, int top) {
			if (h.kind != 0) {
				return;
			}
			Noise.Cell cell = Noise.cell(seed ^ 41, c.x, c.z, 190);
			if (cell.roll(2) > 0.4) {
				return;
			}
			double r = 28 + cell.roll(3) * 12, d = cell.distance();
			if (d >= r) {
				return;
			}
			double angle = Math.atan2(c.z - cell.z(), c.x - cell.x()), mouth = cell.roll(4) * Math.PI * 2;
			if (Math.abs(Math.atan2(Math.sin(angle - mouth), Math.cos(angle - mouth))) < 0.42) {
				return;
			}
			int shell = top + 2 + (int) (32 * Math.pow(1 - d / r, 0.7));
			BlockState stripe = (int) (d / 5) % 3 == 0 ? cloth : (int) (d / 5) % 3 == 1 ? wool2 : wool;
			c.fill(shell - 1, shell, stripe);
		}

		/** A bedspring standing on end: a wire as thick as a plank wound round a hollow, high enough to climb as a stair. */
		private void coil(Column c, Here h, int top) {
			if (h.kind != 3) {
				return;
			}
			Noise.Cell cell = Noise.cell(seed ^ 51, c.x, c.z, 80);
			if (cell.roll(1) > 0.45) {
				return;
			}
			double r = 8 + cell.roll(2) * 3, d = cell.distance();
			if (Math.abs(d - r) > 1.5) {
				return;
			}
			double turn = Math.atan2(c.z - cell.z(), c.x - cell.x()) / (Math.PI * 2) + 0.5;
			int height = 34 + (int) (cell.roll(3) * 28);
			for (int y = top + 1; y <= top + height; y++) {
				double phase = (y - top) / 7.0 - turn;
				if (phase - Math.floor(phase) < 0.5) {
					c.set(y, iron);
				}
			}
		}

		/** A bed leg standing on the floor and holding up the frame: a square post with a foot to it. */
		private void leg(Column c, int top) {
			Noise.Cell cell = Noise.cell(seed ^ 31, c.x, c.z, 520);
			if (cell.roll(1) > 0.55) {
				return;
			}
			double d = cell.distance();
			if (d < 6.5) {
				c.fill(top + 1, top + 3, wood2);
			}
			if (d < 4.6) {
				c.fill(top + 4, SLAT - 1, wood);
			}
		}

		/** Slats along one way with a mattress over them that sags between, and holes worn through it where the light comes in. */
		private void ceiling(Column c) {
			int u = Math.floorMod(c.x, 28);
			if (u < 16) {
				c.fill(SLAT, SLAT + 3, u % 8 < 4 ? wood : wood2);
				c.fill(SLAT + 4, SLAT + 17, quilt);
				return;
			}
			if (Noise.at(seed ^ 21, c.x, c.z, 140) > 0.62) {
				return;
			}
			double bulge = Math.sin(Math.PI * (u - 16 + 0.5) / 12.0) * (0.7 + 0.3 * (0.5 + 0.5 * Noise.at(seed ^ 22, c.x, c.z, 50)));
			c.fill(SLAT - (int) Math.round(8 * bulge), SLAT + 17, quilt);
		}

		@Override
		public void dress(Dresser d) {
			// Dust drifts: pencil stubs standing at a slant, dust bunnies and a long hair.
			d.scatter(0.12, 0, (x, y, z) -> {
				double a = d.range(0.0, Math.PI * 2), len = d.range(16.0, 26.0);
				double dx = Math.cos(a) * len * 0.3, dz = Math.sin(a) * len * 0.3;
				d.beam(x, y, z, x + dx, y + len, z + dz, 1.8, 1.8, pencil);
				d.beam(x + dx, y + len, z + dz, x + dx * 1.12, y + len + 4, z + dz * 1.12, 1.8, 0.3, wool2);
				d.beam(x + dx * 1.1, y + len + 3, z + dz * 1.1, x + dx * 1.12, y + len + 4, z + dz * 1.12, 0.7, 0.3, lead);
			});
			d.scatter(0.8, 0, (x, y, z) -> d.blob(x, y + 1, z, d.range(2.0, 4.5), d.range(1.5, 3.0), d.range(2.0, 4.5), 0.6, true, fluff));
			d.scatter(0.25, 0, (x, y, z) -> d.arch(x, y, z, d.range(0.0, Math.PI), d.range(14.0, 24.0), d.range(3.0, 7.0), 0.5, hair));
			// Marble flats: marbles the size of boulders, coins stood on their edge and buttons lying flat.
			d.scatter(0.22, 1, (x, y, z) -> {
				double r = d.range(4.0, 8.5);
				int pick = d.range(0, 3);
				d.blob(x, y + r * 0.8, z, r, r, r, 0.04, false, marbles[pick]);
				d.blob(x, y + r * 0.8, z, r * 0.5, r * 0.5, r * 0.5, 0.1, false, glassCore);
			});
			d.scatter(0.1, 1, (x, y, z) -> {
				boolean along = d.random.nextBoolean();
				d.blob(x, y + 9, z, along ? 1.4 : 9.5, 9.5, along ? 9.5 : 1.4, 0.04, false, coin);
			});
			d.scatter(0.2, 1, (x, y, z) -> {
				double r = d.range(4.0, 6.5);
				d.disc(x, y + 1, z, r, false, wool2);
				d.disc(x, y + 2, z, r - 1.2, false, wool2);
				for (int i = 0; i < 4; i++) {
					double a = Math.PI / 2 * i + 0.8;
					d.set((int) Math.round(x + Math.cos(a) * r * 0.35), y + 2, (int) Math.round(z + Math.sin(a) * r * 0.35), lead);
				}
			});
			d.scatter(0.5, 1, (x, y, z) -> d.blob(x, y + 1, z, d.range(2.0, 3.5), d.range(1.0, 2.0), d.range(2.0, 3.5), 0.5, true, fluff));
			// The rows: a paper label on a stick at the end of every few boxes.
			d.scatter(0.5, 2, (x, y, z) -> {
				int len = d.range(6, 11);
				d.post(x, y, z, len, wood2);
				d.disc(x, y + len, z, 2.2, false, paper);
			});
			d.scatter(0.6, 2, (x, y, z) -> d.blob(x, y + 1, z, d.range(2.0, 3.5), d.range(1.0, 2.2), d.range(2.0, 3.5), 0.5, true, fluff));
			// Spring fields: rust stains, loose wire and the odd thread of hair.
			d.scatter(0.4, 3, (x, y, z) -> d.blob(x, y + 1, z, 3.5, 1.2, 3.5, 0.4, true, rust));
			d.scatter(0.3, 3, (x, y, z) -> d.arch(x, y, z, d.range(0.0, Math.PI), d.range(10.0, 18.0), d.range(6.0, 12.0), 0.7, iron));
			d.scatter(0.3, 3, (x, y, z) -> d.blob(x, y + 1, z, 2.5, 1.5, 2.5, 0.5, true, fluff));
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("underbed_dust", "Dust Drift", 0.4, 0, "Grey and soft and a great deal of it. Nobody has disturbed it since it was swept under here.");
		kit.block("underbed_plank", "Bare Board", 1.0, 0, "Floorboard from under the bed, where nobody ever bothered with varnish.");
		kit.block("underbed_quilt", "Mattress Ticking", 0.6, 0, "Blue stripes on grey wadding, seen from the wrong side.");
		kit.block("underbed_light", "Door Light", 0.5, 13, "The yellow from a door left open a crack. It lies on the floor in a strip and has not moved once.");
		kit.block("underbed_shelf", "Label Shelf", 1.0, 0, "A shelf for one kind of lost thing. Put what you dug out of the dust on it, one at a time.");
		dustBlock = Blk.of("cc:underbed_dust").getBlock();
		shelfBlock = Blk.of("cc:underbed_shelf").getBlock();
		kit.ore("underbed_dustlode", "Dustlode", 0, 20, 170, 0, Items.GUNPOWDER, "Dust that has had years to think about it and decided to be heavy.");
		kit.ore("underbed_slatiron", "Slatiron", 1, -20, 120, 0, Items.IRON_NUGGET, "Iron out of the slat brackets. It is cold and smells of oil.");
		kit.ore("underbed_bedspring", "Bedspring", 2, -50, 70, 2, Items.COPPER_INGOT, "Wire that was wound once and has been trying to unwind ever since.");
		kit.ore("underbed_lostling", "Lostling", 3, -64, 30, 3, Items.GOLD_NUGGET, "Whatever it was, somebody did look for it. It is warm from being held.");
		kit.part("underbed_lens", "Torch Lens", Items.SPYGLASS, "A round of glass from the front of a torch. Everything seen through it is very close and looking back.");

		kit.armour("underbed_sock", "Sock", new String[] {"Odd Sock", "Dust Quilt", "Quilted Trousers", "Skirting Boots"}, 0x5A7E82, 1.0,
				"A sock pulled over the head with two button eyes sewn on. A coat of quilted dust that sheds as you walk. A bedspring coiled round each forearm.", HEALTH, 40, DEFENSE, 20)
			.two("Settled. +30 Health and +40 Defense.", DEFENSE, 40, HEALTH, 30)
			.four("Settle: stand still for three seconds and the dust lies down on you, for 90 more Defense. Shed: when you are hit and have not been for ten seconds, the coat lets go of its dust. Everything within five blocks is blinded and slowed for three seconds and cut for 120.", STRENGTH, 40)
			.always(player -> {
				UUID id = player.getUUID();
				Vec3 now = player.position(), was = LAST.put(id, now);
				int held = was != null && was.distanceToSqr(now) < 0.4 ? STILL.merge(id, 1, Integer::sum) : 0;
				if (held == 0) {
					STILL.remove(id);
				}
				if (held >= 3) {
					act.buff(player, "underbed_settled", 3.5, DEFENSE, 90);
				}
			})
			.on(1, Kit.onHurt("Shed", 10, "With the whole set worn, a hit after ten quiet seconds blinds and slows everything within five blocks and cuts it for 120.", (player, attacker) -> {
				if (Gear.setForm(player, "underbed_sock") <= 0) {
					return;
				}
				Vec3 at = player.position();
				Gear.nearby(player.level(), at, 5, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 120);
					Acts.effect(each, MobEffects.BLINDNESS, 3, 1);
					Acts.effect(each, MobEffects.SLOWNESS, 3, 2);
				});
				Sfx.circle(player.level(), at.add(0, 0.5, 0), 5, ParticleTypes.WHITE_ASH, 50);
				Sfx.burst(player.level(), at.add(0, 1, 0), ParticleTypes.CLOUD, 30, 0.5);
				Acts.sound(player, "block.wool.break", 1.4, 0.6);
			})).make();

		kit.gear("underbed_bed_slat", "Bed Slat", ItemKind.SWORD, true, "A slat from under the mattress with the screw holes still in it. It is a good deal longer than it looks.",
			List.of(Kit.click("Slide Out", 60, 10, "Everything within twelve blocks is dragged to your feet and cut for 230.", player -> {
				Vec3 at = player.position();
				List<LivingEntity> near = Gear.nearby(player.level(), at, 12, Gear.enemies(player));
				near.forEach(each -> act.strike(player, each, 230));
				Acts.pull(player, at, 12, 1.5);
				Sfx.circle(player.level(), at.add(0, 0.4, 0), 12, ParticleTypes.WHITE_ASH, 60);
				Acts.sound(player, "block.wooden_trapdoor.open", 1.2, 0.6);
			})), DAMAGE, 205, STRENGTH, 85, CRIT_DAMAGE, 45, SPEED, 8);
		kit.gear("underbed_hairpin", "Hairpin", ItemKind.DAGGER, false, "It was lost on a Tuesday. It is not yet clear which one.",
			List.of(Kit.onHit("Mislay", 0, "Every fourth hit loses its target. It is thrown four blocks away from you and cut for 260.", (player, target) -> {
				int n = SLIPS.merge(player.getUUID(), 1, Integer::sum);
				if (n >= 4) {
					SLIPS.put(player.getUUID(), 0);
					act.strike(player, target, 260);
					if (!Gear.resistsControl(target)) {
						Vec3 away = com.civilcraft.slayer.Kit.flat(target.position().subtract(player.position()));
						target.setDeltaMovement(away.x * 1.5, 0.35, away.z * 1.5);
						target.needsSync = true;
					}
					Acts.sound(player, "item.trident.throw", 1.0, 1.6);
				}
			})), DAMAGE, 150, STRENGTH, 70, CRIT_CHANCE, 20, CRIT_DAMAGE, 60, SPEED, 12);
		kit.gear("underbed_broomstick", "Broomstick", ItemKind.SPEAR, false, "What was used to get things out from under here. It got most of them.",
			List.of(Kit.click("Sweep Under", 50, 8, "A thrust fourteen blocks long cuts everything in the line for 240 and pulls it two blocks toward you.", player -> {
				List<LivingEntity> hit = act.lance(player, DUST, 14, 1.6, 240);
				Vec3 at = player.position();
				hit.forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Vec3 way = com.civilcraft.slayer.Kit.flat(at.subtract(each.position()));
						each.setDeltaMovement(way.x * 1.0, 0.2, way.z * 1.0);
						each.needsSync = true;
					}
				});
				Acts.sound(player, "item.trident.throw", 1.2, 0.7);
			})), DAMAGE, 178, STRENGTH, 85, SPEED, 10);
		kit.gear("underbed_marble_sock", "Marble Sock", ItemKind.MACE, false, "One sock and one marble. Both were lost for different reasons.",
			List.of(Kit.click("Roll", 55, 9, "A marble is rolled to the spot you look at. The ring that marks it goes off for 270 and throws everything in it up.", player -> {
				Vec3 at = Acts.aim(player, 12);
				act.blast(player, at, 0x7CC0E8, 3.6, 14, 270, hit -> hit.forEach(each -> {
					if (!Gear.resistsControl(each)) {
						each.setDeltaMovement(0, 0.9, 0);
						each.needsSync = true;
					}
				}));
				Acts.sound(player, "block.amethyst_block.hit", 1.4, 0.6);
			})), DAMAGE, 215, STRENGTH, 95, DEFENSE, 15);
		kit.gear("underbed_dead_torch", "Dead Torch", ItemKind.STAFF, false, "The batteries went in the second week. It works all the same, as long as nobody asks it how.",
			List.of(Kit.click("Shine", 70, 12, "A pool of torchlight lies on the spot you look at for six seconds, five and a half blocks wide. Whatever stands in it is cut for 80 twice a second and drawn a little toward the middle.", player -> {
				Vec3 at = Acts.aim(player, 16);
				Acts.patch(player, at, TORCH, 5.5, 120, each -> {
					act.strike(player, each, 80);
					if (!Gear.resistsControl(each)) {
						Vec3 way = com.civilcraft.slayer.Kit.flat(at.subtract(each.position()));
						each.setDeltaMovement(way.x * 0.25, each.getDeltaMovement().y, way.z * 0.25);
						each.needsSync = true;
					}
				});
				Sfx.circle(player.level(), at.add(0, 0.5, 0), 5, ParticleTypes.END_ROD, 30);
				Acts.sound(player, "block.beacon.activate", 1, 1.8);
			})), DAMAGE, 84, INTELLIGENCE, 228);

		kit.tool(ItemKind.PICKAXE, "underbed_spoon_pick", "Spoon Pick", "A teaspoon bent over a pencil. It digs well and has never been near tea.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "underbed_skirting_axe", "Skirting Axe", "A length of skirting board with a blade on it. It takes whole walls down a plank at a time.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "underbed_dustpan", "Dustpan", "The brush is gone. The pan is perfectly good.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "underbed_lint_rake", "Lint Rake", "A comb for the dust. It has been through every kind.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "underbed_thread_rod", "Thread Rod", "A thread on a pencil, with a bent pin for a hook. What bites was already lost.", null, INTELLIGENCE, 20);

		kit.charm("underbed_dust_mote", "Dust Mote", Items.GUNPOWDER, "One speck. It has been in the air since before anybody got here.",
			"While you sprint you mend 1% of your health every four seconds.", player -> {
				if (player.isSprinting() && Acts.every(player, "underbed_mote", 4)) {
					Acts.heal(player, 0.01);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("underbed_blown_bulb", "Blown Bulb", Items.GLOWSTONE_DUST, "Dead glass. In the right dark it is still the brightest thing about.",
			"While you stand in the dark you have 70 more Strength.", player -> {
				if (player.level().getBrightness(LightLayer.BLOCK, player.blockPosition()) < 4) {
					act.buff(player, "underbed_bulb", 1, STRENGTH, 70);
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("underbed_crust", "Dropped Crust", Items.BREAD, "It was toast. Nobody remembers when it was last warm.", "Eat", "Heals 30% of your health and gives 50 more Strength for 20 seconds.", 25, player -> {
			Acts.heal(player, 0.3);
			act.buff(player, "underbed_crust", 20, STRENGTH, 50);
		}, "minecraft:bread", 1, "minecraft:bone_meal", 1);
		kit.food("underbed_cold_tea", "Cold Tea", Items.HONEY_BOTTLE, "A cup with a skin on it. It has been here longer than the cup.", "Drink",
			"Heals 10% of your health and gives 60 more Intelligence and 20 more Speed for 30 seconds.", 40, player -> {
				Acts.heal(player, 0.1);
				act.buff(player, "underbed_tea", 30, INTELLIGENCE, 60, SPEED, 20);
			}, "minecraft:glass_bottle", 1, "minecraft:bone_meal", 1);
		kit.odd("underbed_plug", "Night-Light Plug", Items.STICK, "Two brass pins and a short cord. It fits nothing here and is the most important thing in the room.",
			Kit.click("Pull the Plug", 50, 30, "Everything within seven blocks goes dark. Whatever was hunting you loses you for four seconds and you cannot be seen for as long. Anything near is cut for 80.", player -> {
				Vec3 at = player.position();
				Gear.nearby(player.level(), at, 7, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 80);
					Acts.effect(each, MobEffects.BLINDNESS, 4, 1);
				});
				Acts.effect(player, MobEffects.INVISIBILITY, 4, 1);
				Sfx.circle(player.level(), at.add(0, 0.3, 0), 7, ParticleTypes.ASH, 60);
				Acts.sound(player, "block.beacon.deactivate", 1.4, 1.4);
			}));

		lostThings();
		creatures(kit);
		site("underbed_label_row", "The Label Row", 4, "underbed_bunny", "underbed_bunny", "underbed_stray");
		site("underbed_sock_tent", "The Sock Tent", 3, "underbed_stray", "underbed_stray", "underbed_bunny");
		site("underbed_clip_bridge", "The Hair Clip", 3, "underbed_bunny", "underbed_stray", "underbed_stray");
		site("underbed_card_house", "The Card House", 3, "underbed_stray", "underbed_bunny", "underbed_stray");
		kit.loot("underbed_label_row", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("underbed_crust", 1, 3, 0.6), Loot.drop("underbed_button", 1, 4, 0.5), Loot.rare("underbed_dust_mote", 0.02));
		kit.loot("underbed_sock_tent", Loot.drop("minecraft:string", 3, 9, 0.7), Loot.drop("underbed_lost_sock", 1, 2, 0.5), Loot.drop("underbed_cold_tea", 1, 2, 0.5),
			Loot.rare("underbed_blown_bulb", 0.02));
		kit.loot("underbed_clip_bridge", Loot.drop("minecraft:iron_nugget", 4, 12, 0.7), Loot.drop("underbed_coin", 1, 3, 0.5), Loot.drop("underbed_crust", 1, 2, 0.5));
		kit.loot("underbed_card_house", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("underbed_button", 1, 4, 0.5), Loot.drop("underbed_marble", 1, 3, 0.5), Loot.rare("underbed_dust_mote", 0.02));
		kit.loot("underbed_torch_floor", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("underbed_cold_tea", 2, 4, 0.8), Loot.drop("underbed_marble", 2, 5, 0.7));
		kit.loot("underbed_the_gap", Loot.drop("underbed_plug", 1, 1, 1.0), Loot.drop("underbed_crust", 2, 4, 0.8));
		kit.loot("underbed_plug_hole", Loot.drop("minecraft:bone_meal", 3, 8, 0.7), Loot.drop("underbed_marble", 1, 3, 0.6));
		kit.loot("underbed_shoebox", Loot.drop("underbed_crust", 2, 4, 0.8), Loot.drop("underbed_cold_tea", 1, 3, 0.7), Loot.drop("underbed_coin", 1, 3, 0.4));
		hook();
	}

	/** The four kinds of lost thing and the charm each shelf pays. They are plain materials until a shelf is filled. */
	private void lostThings() {
		Object[][] kinds = {{"underbed_marble", "Marble", Items.CLAY_BALL, "A glass one. It went under the bed and kept rolling."},
			{"underbed_lost_sock", "Odd Sock", Items.LEATHER, "Its pair is somewhere. This one is sure of it."},
			{"underbed_button", "Button", Items.IRON_NUGGET, "Four holes and no coat."}, {"underbed_coin", "Penny", Items.GOLD_NUGGET, "Heads, as far as anyone can tell."}};
		List<String> ids = new ArrayList<>();
		for (Object[] kind : kinds) {
			String id = (String) kind[0];
			CustomItem.of(id, (String) kind[1], ItemKind.MATERIAL, Rarity.COMMON).look(com.civilcraft.items.Look.of((net.minecraft.world.item.Item) kind[2]).model("flat/" + id))
				.lore("&7" + kind[3], "&8Dug out of the dust in copy " + label + ".", "&8Right click a shelf at the post with it.").source(Source.EVENT).sell(3).register();
			ids.add(id);
		}
		String[][] charms = {{"underbed_marble_charm", "Marble Pocket", "A marble that has been in a pocket long enough to be warm.", "While you sprint you have 40 more Speed and 60 more Defense."},
			{"underbed_pair_charm", "Matched Pair", "Two socks that finally found each other and will not be moved.", "You and everyone within six blocks of you mend 1% of your health every five seconds."},
			{"underbed_button_charm", "Button Tin", "A tin of buttons that never matched anything.", "While your health is under half you have 90 more Defense."},
			{"underbed_coin_charm", "Lucky Penny", "It lands the same way up every time and nobody dares check which.", "Every ten seconds it comes down one way or the other: 60 more Strength or 60 more Defense for ten seconds."}};
		for (String[] charm : charms) {
			CustomItem.of(charm[0], charm[1], ItemKind.RELIC, Rarity.RARE).look(com.civilcraft.items.Look.of(Items.AMETHYST_SHARD).model(charm[0]))
				.stats(HEALTH, (int) Math.round(35 * power()), DEFENSE, (int) Math.round(12 * power())).lore("&7" + charm[2], "&a" + charm[3], "&8Only a full shelf at the post pays one.")
				.tier(tier()).source(Source.EVENT).sell(2_000).register();
			ids.add(charm[0]);
		}
		ItemTags.file("Copy " + label + " | " + name + ", the shelves", ids.toArray(String[]::new));
	}

	/** Digging, the shelves and the four charms they pay, which are all things that happen outside a single move. */
	private void hook() {
		if (armed) {
			return;
		}
		armed = true;
		PlayerBlockBreakEvents.AFTER.register((level, player, pos, state, entity) -> {
			if (!(level instanceof ServerLevel world) || !(player instanceof ServerPlayer who) || state.getBlock() != dustBlock || !(Copies.of(world) instanceof UnderTheBed)) {
				return;
			}
			if (world.getRandom().nextInt(9) != 0) {
				return;
			}
			int total = LOST.stream().mapToInt(Lost::weight).sum(), roll = world.getRandom().nextInt(total);
			for (Lost lost : LOST) {
				roll -= lost.weight();
				if (roll < 0) {
					Gathering.give(who, CustomItems.stack(lost.id(), 1));
					Txt.actionBar(who, "&7You dig out something small. " + lost.name() + ".");
					Acts.sound(who, "block.sand.break", 1.0, 1.4);
					return;
				}
			}
		});
		UseBlockCallback.EVENT.register((player, level, hand, hit) -> {
			if (!(level instanceof ServerLevel world) || !(player instanceof ServerPlayer who) || hand != InteractionHand.MAIN_HAND
				|| world.getBlockState(hit.getBlockPos()).getBlock() != shelfBlock || !(Copies.of(world) instanceof UnderTheBed)) {
				return InteractionResult.PASS;
			}
			shelve(who, who.getItemInHand(hand));
			return InteractionResult.SUCCESS;
		});
		ServerLifecycleEvents.SERVER_STARTED.register(server -> Tasks.every(20, UnderTheBed::charms));
	}

	private static void shelve(ServerPlayer player, ItemStack stack) {
		String id = CustomItems.idOf(stack);
		Lost kind = LOST.stream().filter(each -> each.id().equals(id)).findFirst().orElse(null);
		Ledger book = LEDGER.get();
		Map<String, Integer> mine = book.held.computeIfAbsent(player.getUUID().toString(), key -> new HashMap<>());
		if (kind == null) {
			StringBuilder line = new StringBuilder("&7The shelves hold");
			for (Lost each : LOST) {
				line.append(" ").append(each.name()).append(" ").append(mine.getOrDefault(each.id(), 0)).append(" of ").append(each.need()).append(".");
			}
			Txt.actionBar(player, line.toString());
			return;
		}
		if (!player.isCreative()) {
			stack.shrink(1);
		}
		int now = mine.merge(kind.id(), 1, Integer::sum);
		Acts.sound(player, "block.wooden_trapdoor.close", 0.8, 1.4);
		if (now < kind.need()) {
			Txt.actionBar(player, "&7" + kind.name() + " shelf: " + now + " of " + kind.need() + ".");
			LEDGER.markDirty();
			return;
		}
		mine.put(kind.id(), 0);
		List<String> paid = book.paid.computeIfAbsent(player.getUUID().toString(), key -> new ArrayList<>());
		if (!paid.contains(kind.id())) {
			paid.add(kind.id());
			Gathering.give(player, CustomItems.stack(kind.charm(), 1));
			Txt.actionBar(player, "&aThe " + kind.name() + " shelf is full. Something has been left on it for you.");
		} else {
			Gathering.give(player, CustomItems.stack("pure_underbed_lostling", 3));
			Txt.actionBar(player, "&aThe " + kind.name() + " shelf is full again. It pays in Lostling this time.");
		}
		Sfx.burst(player.level(), player.position().add(0, 1.2, 0), ParticleTypes.END_ROD, 20, 0.4);
		Acts.sound(player, "block.amethyst_block.chime", 1.2, 1.0);
		LEDGER.markDirty();
	}

	/** The four shelf charms. They work wherever they are carried. */
	private static void charms() {
		if (acts == null) {
			return;
		}
		for (ServerPlayer player : Tasks.server().getPlayerList().getPlayers()) {
			if (player.isSpectator() || !player.isAlive()) {
				continue;
			}
			if (Relics.has(player, "underbed_marble_charm") && player.isSprinting()) {
				acts.buff(player, "underbed_marble", 2.5, SPEED, 40, DEFENSE, 60);
			}
			if (Relics.has(player, "underbed_pair_charm") && Acts.every(player, "underbed_pair", 5)) {
				for (ServerPlayer other : player.level().players()) {
					if (other.isAlive() && other.distanceToSqr(player) <= 36) {
						Acts.heal(other, 0.01);
					}
				}
			}
			if (Relics.has(player, "underbed_button_charm") && player.getHealth() < player.getMaxHealth() * 0.5) {
				acts.buff(player, "underbed_button", 2.5, DEFENSE, 90);
			}
			if (Relics.has(player, "underbed_coin_charm") && Acts.every(player, "underbed_penny", 10)) {
				if (player.getRandom().nextBoolean()) {
					acts.buff(player, "underbed_penny", 10, STRENGTH, 60);
				} else {
					acts.buff(player, "underbed_penny", 10, DEFENSE, 60);
				}
			}
		}
	}

	private void creatures(Kit kit) {
		bunny = kit.creature(MobType.define("underbed_bunny", EntityTypes.ZOMBIE).name("Dust Bunny").hp(26).speed(0.9).every(70, mob -> {
			// It bursts when it reaches you and leaves the air grey. Step back out of the cloud.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 64) {
				Vec3 at = mob.position();
				ServerLevel level = (ServerLevel) mob.level();
				Telegraph.circle(level, at, 3.6, 26, DUST).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 3.6) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.06).knockback(0));
						Acts.effect(player, MobEffects.BLINDNESS, 2.5, 1);
					}
					Sfx.burst(level, at.add(0, 1, 0), ParticleTypes.WHITE_ASH, 40, 0.6);
				});
				Acts.sound(mob, "block.wool.hit", 1.0, 0.6);
			}
		}), Look.suit("underbed_bunny").withHead());
		stray = kit.creature(MobType.define("underbed_stray", EntityTypes.ZOMBIE).name("Odd Sock").hp(22).speed(0.85).every(60, mob -> {
			// It is looking for its pair and takes you for it. It throws itself the last few blocks.
			if (mob.getTarget() instanceof ServerPlayer player) {
				double gap = player.distanceToSqr(mob);
				if (gap > 16 && gap < 196) {
					Vec3 way = com.civilcraft.slayer.Kit.flat(player.position().subtract(mob.position()));
					mob.setDeltaMovement(way.x * 0.9, 0.5, way.z * 0.9);
					mob.needsSync = true;
					Acts.sound(mob, "entity.rabbit.jump", 1.0, 0.5);
				}
			}
		}), Look.suit("underbed_stray").withHead());
		tidier = kit.creature(MobType.define("underbed_tidier", EntityTypes.VINDICATOR).name("Tidier").hp(46).speed(1.0).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:name_tag").every(50, mob -> {
				// It files you. A label is marked on the ground where you stand and anything still in it is slowed.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 25 && player.distanceToSqr(mob) < 196) {
					Vec3 at = player.position();
					Telegraph.circle((ServerLevel) mob.level(), at, 2.6, 30, LABEL).onFire(() -> {
						if (player.isAlive() && player.position().distanceTo(at) <= 2.6) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.09).knockback(0));
							Acts.effect(player, MobEffects.SLOWNESS, 3, 3);
						}
					});
					Acts.sound(mob, "entity.item_frame.place", 1.2, 0.7);
				}
			}), Look.suit("underbed_tidier").withHead());
		local(bunny, 6);
		local(stray, 4);
		hunter(tidier);
		body = kit.creature(CopyBoss.body("underbed_look", "The Look Under", EntityTypes.ZOMBIE, 3.4), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new TheLookUnder(this, level, centre, participants);
	}

	/**
	 * The Look Under: a face as big as a hill, lying on its cheek in a gap in the skirting at the edge of the world and looking in with a
	 * torch. It never blinks. Its beam sweeps the floor and drags what it lands on out toward the face, it looks straight across the
	 * room at anyone with nothing in the way, it files everyone where they stand and later it brings a hand down.
	 */
	private static final class TheLookUnder extends CopyBoss {
		TheLookUnder(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("underbed_plug", 0.06), rare("underbed_blown_bulb", 0.06));
			basicAttack(pct(10), 1.8);
			move(beam(), 1.8, 14);
			move(putAway(), 1.6, 12);
			move(look(), 2.0, 17);
			move(circles("Fingers", DUST, 3.2, 17, Blk.of("cc:underbed_dust"), target -> round(target.position(), 5, 5, boss().getRandom().nextDouble() * 6)), 1.4, 9);
			move(lanes("Draught", PALE, 2.2, 20, target -> {
				List<Vec3> ends = new ArrayList<>();
				for (Vec3 each : everyone()) {
					Vec3 way = com.civilcraft.slayer.Kit.flat(each.subtract(boss().position()));
					ends.add(boss().position());
					ends.add(boss().position().add(way.scale(32)));
				}
				return ends;
			}), 1.4, 8);
			move(hand().fromPhase(2), 2.0, 22);
			phase(0.6, () -> {
				say("&7The torch steadies. It has seen something move.");
				call(bunny, 2, 9);
			});
			phase(0.3, () -> {
				say("&7The face comes a little further in. It is not in a hurry.");
				call(stray, 2, 9);
				call(bunny, 2, 11);
			});
		}

		/** The torch sweeps across the floor in a fan. Whoever it lands on is pulled hard toward the face. */
		private Move beam() {
			return Move.of("The Beam", (fight, target, windup) -> {
				Vec3 at = boss().position();
				Vec3 first = com.civilcraft.slayer.Kit.flat(target.position().subtract(at));
				double base = Math.atan2(first.z, first.x) - 0.84;
				for (int i = 0; i < 7; i++) {
					double a = base + i * 0.28;
					Vec3 to = at.add(Math.cos(a) * 34, 0, Math.sin(a) * 34);
					Telegraph mark = Telegraph.line(level(), at, to, 3.0, windup + i * 8, TORCH);
					fight.mark(mark, () -> {
						for (ServerPlayer caught : fight.hit(mark, pct(11), 0.0, at)) {
							Vec3 drag = com.civilcraft.slayer.Kit.flat(at.subtract(caught.position()));
							caught.setDeltaMovement(drag.x * 1.2, 0.3, drag.z * 1.2);
							caught.connection.send(new ClientboundSetEntityMotionPacket(caught));
						}
						com.civilcraft.vfx.Beam.fire(level(), at.add(0, 0.8, 0), to.add(0, 0.8, 0), new com.civilcraft.vfx.Beam.Options(TORCH, 0.5f, 6, true));
					});
				}
				Acts.sound(boss(), "block.beacon.power_select", 2, 0.6);
			});
		}

		/** Everybody is marked where they stand. Anyone still there when it lands is put away: thrown to the face and slowed. */
		private Move putAway() {
			return Move.of("Put Away", (fight, target, windup) -> {
				for (ServerPlayer player : fight.present()) {
					Vec3 at = player.position();
					Telegraph mark = Telegraph.circle(level(), at, 3.0, windup, LABEL);
					fight.mark(mark, () -> {
						for (ServerPlayer caught : fight.hit(mark, pct(13), 0.0, at)) {
							Vec3 drag = com.civilcraft.slayer.Kit.flat(boss().position().subtract(caught.position()));
							caught.setDeltaMovement(drag.x * 1.6, 0.5, drag.z * 1.6);
							caught.connection.send(new ClientboundSetEntityMotionPacket(caught));
							Acts.effect(caught, MobEffects.SLOWNESS, 3, 3);
						}
						Sfx.burst(level(), at.add(0, 1, 0), ParticleTypes.WHITE_ASH, 24, 0.4);
					});
				}
				Acts.sound(boss(), "entity.item_frame.place", 2, 0.5);
			});
		}

		/** The eye turns on the room. Anyone it can see straight along a line is struck. Anything solid in the way is cover. */
		private Move look() {
			return Move.of("The Look", (fight, target, windup) -> {
				Vec3 eye = boss().position().add(0, 4.5, 0);
				Telegraph whole = Telegraph.circle(level(), boss().position(), 31, windup + 30, PALE);
				fight.cue(SoundEvents.EVOKER_PREPARE_ATTACK, 0.5f);
				fight.mark(whole, () -> {
					for (ServerPlayer player : fight.present()) {
						boolean covered = level().clip(new ClipContext(eye, player.getEyePosition(), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, boss())).getType() != HitResult.Type.MISS;
						if (!covered && player.isAlive()) {
							Damage.deal(player, boss(), Hit.mob(damage(pct(25))).knockback(0));
							Sfx.burst(level(), player.position().add(0, 1, 0), ParticleTypes.END_ROD, 20, 0.3);
						}
					}
					Acts.sound(boss(), "block.beacon.deactivate", 3, 0.5);
				});
			});
		}

		/** A hand comes down: five fingers across the floor from the wrist and a palm where they meet. */
		private Move hand() {
			return Move.of("The Hand", (fight, target, windup) -> {
				Vec3 at = boss().position();
				Vec3 first = com.civilcraft.slayer.Kit.flat(target.position().subtract(at));
				double base = Math.atan2(first.z, first.x) - 0.6;
				for (int i = 0; i < 5; i++) {
					double a = base + i * 0.3;
					Vec3 to = at.add(Math.cos(a) * 36, 0, Math.sin(a) * 36);
					Telegraph mark = Telegraph.line(level(), at, to, 4.0, windup, DUST);
					fight.mark(mark, () -> fight.hit(mark, pct(22), 0.8, at));
				}
				Telegraph palm = Telegraph.circle(level(), at, 6, windup, LABEL);
				fight.mark(palm, () -> {
					fight.hit(palm, pct(28), 1.0, at);
					Sfx.circle(level(), at.add(0, 0.5, 0), 6, ParticleTypes.WHITE_ASH, 60);
					Acts.sound(boss(), "block.wool.fall", 3, 0.4);
				});
				Acts.sound(boss(), "block.wooden_trapdoor.open", 2, 0.4);
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState skin = Blk.of("pink_terracotta"), skin2 = Blk.of("terracotta"), brow = Blk.of("brown_concrete"), hair = Blk.of("brown_wool"), white = Blk.of("white_concrete"),
				iris = Blk.of("cyan_concrete"), dark = Blk.of("black_concrete"), mouth = Blk.of("red_concrete"), grey = Blk.of("gray_concrete"), steel = Blk.of("light_gray_concrete"),
				lens = Blk.of("sea_lantern");
			Body face = Body.on(boss())
				.block(skin, 0, 4.0, 0, 9f, 8f, 7f).block(skin2, -4.2, 2.2, 0.6, 3.6f, 4.4f, 7.4f).block(hair, 1.0, 8.4, -0.4, 9f, 1.6f, 6.4f)
				.block(brow, 1.8, 6.4, 3.3, 5.4f, 0.8f, 1.0f).block(white, 1.8, 4.5, 3.4, 3.8f, 3.4f, 0.9f).block(iris, 1.8, 4.5, 3.9, 2.0f, 2.0f, 0.5f)
				.block(dark, 1.8, 4.5, 4.2, 0.9f, 0.9f, 0.3f).block(white, 2.4, 5.0, 4.4, 0.4f, 0.4f, 0.2f).block(skin2, -1.6, 3.4, 3.8, 2.4f, 3.2f, 2.0f)
				.block(dark, -1.6, 2.4, 4.7, 1.4f, 0.4f, 0.4f).block(mouth, -3.4, 2.6, 3.4, 0.9f, 3.8f, 0.9f).block(dark, 1.8, 6.0, 3.9, 4.4f, 0.3f, 0.5f)
				.block(skin, 6.8, 2.4, 2.0, 3.0f, 3.4f, 3.0f).block(skin2, 6.6, 4.2, 3.8, 2.4f, 0.9f, 1.6f).block(skin2, 6.6, 3.2, 3.8, 2.4f, 0.9f, 1.6f)
				.block(skin2, 6.6, 2.2, 3.8, 2.4f, 0.9f, 1.6f).block(skin, 5.6, 3.0, 2.4, 1.0f, 2.6f, 1.2f)
				.block(grey, 8.6, 3.2, 5.2, 1.2f, 1.2f, 6.0f).block(steel, 8.6, 3.2, 8.6, 2.6f, 2.6f, 1.6f).block(lens, 8.6, 3.2, 9.5, 2.0f, 2.0f, 0.4f);
			face.start();
			onCleanup(face::stop);
		}
	}
}
