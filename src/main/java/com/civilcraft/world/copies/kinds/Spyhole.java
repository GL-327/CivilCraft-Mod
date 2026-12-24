package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Ids;
import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.gather.Gathering;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.mobs.Loot;
import com.civilcraft.mobs.MobProfile;
import com.civilcraft.mobs.MobType;
import com.civilcraft.mobs.Mobs;
import com.civilcraft.mobs.boss.Move;
import com.civilcraft.mobs.look.Look;
import com.civilcraft.slayer.Body;
import com.civilcraft.stats.Vitals;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.stats.damage.Strike;
import com.civilcraft.vfx.Beam;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Telegraph;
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
import java.util.Comparator;
import java.util.List;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy E2, Spyhole. Subject: the spyhole in one front door, made from The Doors. A street seen through a fisheye: wherever the middle is
 * the street swells, and out toward the rim the same street squeezes smaller and closer until a hill is a hand high. The rim is a wall
 * of dark painted wood. The one thing only this copy does is the squeeze: ore dug near the rim comes out packed and twice as much,
 * creatures in the middle are swollen and drop more, and the miles shorten the nearer you walk to the edge.
 */
public final class Spyhole extends Copy {
	private static final String[] PARTS = {"front_gardens", "pavement_run", "gate_rows", "painted_rim"};
	/** Blocks from the middle to the wall of painted wood. */
	private static final int R = 1000;
	private static final int BASE = 80;
	private static final int BRASS = 0xC8A24A;
	private static final int GLASS = 0xBFE0EA;
	private static final int WOOD = 0x4A3426;
	private static final Identifier SIZE_ID = Ids.of("spyhole_swell");
	private static final String FIGURE = "spyhole_figure";
	private static boolean armed;
	private static Acts acts;
	private static MobType squinter;
	private static MobType bystander;
	private static MobType caller;
	private static MobType body;

	public Spyhole() {
		super(Letter.E, 2, "Spyhole", 0x8FB0C8);
	}

	@Override
	public String subject() {
		return "the spyhole in one front door of D-2, lens intact";
	}

	@Override
	public String subjectPlace() {
		return "spyhole_the_lens";
	}

	@Override
	public String thinPointPlace() {
		return "spyhole_open_eye";
	}

	@Override
	public String postPlace() {
		return "spyhole_post";
	}

	@Override
	public String arrival() {
		return "Reading: close. Everything near you is large and everything far is small. Somebody on the step is looking at you.";
	}

	@Override
	public BlockPos arrivalHint() {
		return new BlockPos(0, 0, 0);
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:spyhole_kerb", "cc:spyhole_tarmac");
	}

	@Override
	public String bossPlace() {
		return "spyhole_doorstep";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Street(seed);
	}

	// the lens

	/** Street units for every block at this distance from the middle, as a share of the way to the rim. */
	private static double warp(double t) {
		double tt = Math.min(t, 0.995);
		return 0.51 / (1.02 - tt * tt);
	}

	/** Blocks for every street unit: 2 in the middle and a fraction at the rim. */
	private static double size(double t) {
		double tt = Math.min(t, 0.995);
		return Math.pow(1.02 - tt * tt, 2) / (0.51 * (1.02 + tt * tt));
	}

	private static double share(double x, double z) {
		return Math.hypot(x, z) / R;
	}

	/**
	 * Out toward the rim the miles shorten: speed rises with the distance from the middle. Now and then something small goes wrong and
	 * nobody says what: an eye in the sky, three knocks from under the ground and a small figure out at the rim in what you are wearing.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		double t = share(player.getX(), player.getZ());
		if (t > 0.45 && acts != null) {
			acts.buff(player, "spyhole_squeeze", 2.5, SPEED, (int) Math.min(70, (t - 0.45) * 130));
		}
		int roll = level.getRandom().nextInt(1200);
		if (roll < 3) {
			eye(player, level);
		} else if (roll < 6) {
			knocks(player, level);
		} else if (roll < 9 && t > 0.5 && t < 0.9) {
			figure(player, level);
		}
	}

	private static void drawEye(ServerLevel level, Vec3 at, double open) {
		for (int i = 0; i < 90; i++) {
			double a = Math.PI * 2 * i / 90;
			level.sendParticles(ParticleTypes.END_ROD, at.x + Math.cos(a) * 26, at.y, at.z + Math.sin(a) * 11 * open, 1, 0, 0, 0, 0);
		}
		if (open > 0.3) {
			for (int i = 0; i < 40; i++) {
				double a = Math.PI * 2 * i / 40;
				level.sendParticles(ParticleTypes.ELECTRIC_SPARK, at.x + Math.cos(a) * 8, at.y, at.z + Math.sin(a) * 8 * open, 1, 0, 0, 0, 0);
			}
			for (int i = 0; i < 16; i++) {
				double a = Math.PI * 2 * i / 16;
				level.sendParticles(ParticleTypes.ASH, at.x + Math.cos(a) * 3.2, at.y, at.z + Math.sin(a) * 3.2 * open, 1, 0, 0, 0, 0);
			}
		}
	}

	/** An eye fills the sky for a second, blinks and is gone. */
	private static void eye(ServerPlayer player, ServerLevel level) {
		Vec3 at = player.position().add(0, 46, 0);
		Acts.sound(player, "entity.warden.heartbeat", 1.0, 0.7);
		double[] opens = {1, 1, 1, 0.5, 0.15, 0.02};
		for (int i = 0; i < opens.length; i++) {
			double open = opens[i];
			Tasks.later(i * 5, () -> drawEye(level, at, open));
		}
		Tasks.later(25, () -> Acts.sound(player, "block.iron_door.close", 1.0, 0.6));
	}

	/** Three knocks come up through the ground. */
	private static void knocks(ServerPlayer player, ServerLevel level) {
		int[] gaps = {0, 12, 30};
		for (int gap : gaps) {
			Tasks.later(gap, () -> Acts.sound(level, player.position().add(0, -3, 0), "block.wooden_door.close", 0.8, 0.5));
		}
	}

	/** Out at the rim, very small, somebody stands with their back to you wearing what you are wearing. */
	private static void figure(ServerPlayer player, ServerLevel level) {
		Vec3 look = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
		double x = player.getX() + look.x * 70, z = player.getZ() + look.z * 70;
		if (!level.hasChunk((int) Math.floor(x) >> 4, (int) Math.floor(z) >> 4)) {
			return;
		}
		int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(x), (int) Math.floor(z));
		ArmorStand stand = new ArmorStand(EntityTypes.ARMOR_STAND, level);
		stand.setPos(x, y, z);
		stand.setYRot(player.getYRot());
		stand.setNoGravity(true);
		stand.setPermanentlyInvulnerable(true);
		stand.setShowArms(true);
		stand.setNoBasePlate(true);
		stand.setSilent(true);
		stand.addTag(FIGURE);
		AttributeInstance scale = stand.getAttribute(Attributes.SCALE);
		if (scale != null) {
			scale.setBaseValue(0.3);
		}
		for (EquipmentSlot slot : new EquipmentSlot[] {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET}) {
			stand.setItemSlot(slot, player.getItemBySlot(slot).copy());
		}
		if (!level.addFreshEntity(stand)) {
			return;
		}
		Tasks.Handle[] watch = new Tasks.Handle[1];
		int[] left = {26};
		watch[0] = Tasks.every(10, () -> {
			if (!stand.isAlive() || --left[0] <= 0 || !player.isAlive() || player.distanceTo(stand) < 24) {
				stand.discard();
				watch[0].cancel();
			}
		});
	}

	// the land

	/**
	 * A circle of street laid on a lens. The street is a grid of roads with lots between them, worked out in street units, and
	 * each block's place in it is stretched by {@link #warp}: big and slow in the middle, tiny and quick at the rim. Past 82
	 * parts in a hundred of the way out the street is too small to read as streets and turns to a speckle of lawn, road and kerb.
	 * The last of it is a wall of dark painted wood.
	 */
	private static final class Street extends Land {
		private static final int P = 96;
		private final BlockState verge = b("cc:spyhole_verge"), tarmac = b("cc:spyhole_tarmac"), kerb = b("cc:spyhole_kerb"), rim = b("cc:spyhole_rim_wood"), bed = b("bedrock"),
			air = b("air"), leaves = b("oak_leaves[persistent=true]"), white = b("white_concrete"), red = b("red_concrete"), grey = b("light_gray_concrete"), dark = b("black_concrete"),
			poppy = b("poppy"), dande = b("dandelion"), lantern = b("lantern"), bars = b("iron_bars"), fence = b("oak_fence"), bin = b("gray_concrete");

		Street(long seed) {
			super(seed);
		}

		@Override
		public int seaLevel() {
			return 60;
		}

		private int kindOf(double ux, double uz, double t) {
			return t >= 0.86 ? 3 : (int) (Noise.cell(seed ^ 1, ux, uz, 320).roll(1) * 3);
		}

		private final class Here {
			int top;
			/** 0 verge, 1 tarmac, 2 kerb, 3 painted wood. */
			int cover;
			int rise;
			boolean hedge;
			int kind;
			double t;

			Here(int x, int z) {
				t = share(x, z);
				if (t >= 0.985) {
					cover = 3;
					kind = 3;
					top = t >= 1.0 ? 150 : BASE + 4 + (int) (Noise.step(0.985, 1.0, t) * 60);
					return;
				}
				double w = warp(t), ux = x * w, uz = z * w, big = size(t);
				kind = kindOf(ux, uz, t);
				double amp = 30 * Math.min(1, Math.pow(big, 0.75));
				double hills = amp * (0.5 + 0.5 * Noise.layers(seed ^ 3, ux, uz, 130, 3));
				double dome = 24 * Math.pow(Math.max(0, 1 - t / 0.3), 2);
				int ground = (int) Math.round(BASE + hills + dome);
				if (big < 0.18) {
					double roll = Noise.unit(Noise.hash(seed ^ 9, (long) Math.floor(ux / 7), (long) Math.floor(uz / 7)));
					cover = roll < 0.55 ? 0 : roll < 0.8 ? 1 : 2;
					top = ground - (cover == 1 ? 1 : 0);
					return;
				}
				int a = Math.floorMod((int) Math.floor(ux), P), b = Math.floorMod((int) Math.floor(uz), P);
				int dx = Math.min(a, P - a), dz = Math.min(b, P - b), d = Math.min(dx, dz);
				int along = dx < dz ? b : a;
				int half = kind == 1 ? 14 : 8;
				top = ground;
				if (d < half) {
					cover = 1;
					top = ground - 1;
				} else if (d < half + 3) {
					cover = 2;
				} else {
					int lot = d - half - 3;
					cover = 0;
					boolean path = kind == 0 && Math.floorMod(along, 48) >= 21 && Math.floorMod(along, 48) < 27 && lot < 18;
					if (kind == 1 && lot < 12) {
						cover = 2;
					} else if (path) {
						cover = 2;
					} else if (kind == 0 && lot >= 16 && lot < 18) {
						rise = big >= 1 ? 2 : 1;
						hedge = true;
					} else if (kind == 2 && (lot == 6 || lot == 7) && (Math.floorMod(along, 24) < 9 || Math.floorMod(along, 24) >= 15)) {
						cover = 2;
						rise = 1;
					}
				}
			}
		}

		@Override
		public int surface(int x, int z) {
			return new Here(x, z).top;
		}

		@Override
		public int biome(int x, int z) {
			double t = share(x, z);
			if (t >= 0.86) {
				return 3;
			}
			double w = warp(t);
			return kindOf(x * w, z * w, t);
		}

		@Override
		public void column(Column c) {
			Here h = new Here(c.x, c.z);
			int top = h.top;
			c.set(c.minY, bed);
			c.fill(c.minY + 1, top, h.cover == 3 ? rim : kerb);
			if (h.cover != 3) {
				for (int y = c.minY + 2; y < top - 3; y++) {
					if (Math.floorMod(y * 2 + (int) (c.x * 0.15 + c.z * 0.1), 19) < 3) {
						c.set(y, tarmac);
					}
				}
				double reach = 0.08 * Math.min(1.2, Math.sqrt(size(h.t)));
				for (int y = -40; y < top - 8; y += 4) {
					double a = Noise.at(seed ^ 31, c.x, y, c.z, 38), b2 = Noise.at(seed ^ 32, c.x, y, c.z, 38);
					if (Math.abs(a) < reach && Math.abs(b2) < reach) {
						c.fill(y, y + 3, air);
					}
				}
			}
			switch (h.cover) {
				case 0 -> {
					c.fill(top - 2, top - 1, verge);
					c.set(top, verge);
				}
				case 1 -> c.set(top, tarmac);
				case 2 -> c.set(top, kerb);
				default -> c.set(top, (c.x + c.z) % 7 == 0 ? dark : rim);
			}
			if (h.rise > 0) {
				c.fill(top + 1, top + h.rise, h.hedge ? leaves : kerb);
			}
		}

		@Override
		public void dress(Dresser d) {
			// Gardens: flowerbeds and bird baths, as big as the lens makes them.
			d.scatter(1.2, 0, (x, y, z) -> {
				double k = Math.min(2.0, size(share(x, z)));
				if (k < 0.3) {
					return;
				}
				d.patch(x, y, z, (int) Math.round(3 * k), (int) Math.round(8 * k), d.range(0, 1) == 0 ? poppy : dande);
			});
			d.scatter(0.2, 0, (x, y, z) -> {
				double k = Math.min(2.0, size(share(x, z)));
				if (k < 0.4) {
					return;
				}
				int h = (int) Math.max(1, Math.round(2 * k));
				d.post(x, y, z, h, kerb);
				d.disc(x, y + h, z, 1.5 * k + 0.5, false, kerb);
			});
			// Pavements: postboxes, lamp posts and bins.
			d.scatter(0.25, 1, (x, y, z) -> {
				double k = Math.min(2.0, size(share(x, z)));
				if (k < 0.4) {
					return;
				}
				int h = (int) Math.max(2, Math.round(3 * k));
				d.post(x, y, z, h, red);
				d.post(x + 1, y, z, h, red);
				d.set(x, y + h, z, dark);
				d.set(x + 1, y + h, z, dark);
			});
			d.scatter(0.3, 1, (x, y, z) -> {
				double k = Math.min(2.0, size(share(x, z)));
				if (k < 0.4) {
					return;
				}
				int h = (int) Math.max(4, Math.round(7 * k));
				d.post(x, y, z, h, bars);
				d.set(x, y + h, z, lantern);
			});
			d.scatter(0.4, 1, (x, y, z) -> d.blob(x, y, z, 1.4, 1.6, 1.4, 0.2, false, bin));
			// Gate rows: gate arches and washing lines.
			d.scatter(0.3, 2, (x, y, z) -> {
				double k = Math.min(2.0, size(share(x, z)));
				if (k < 0.4) {
					return;
				}
				d.arch(x, y, z, d.range(0.0, Math.PI), 5 * k + 2, 3 * k + 1, 0.8, white);
			});
			d.scatter(0.5, 2, (x, y, z) -> d.post(x, y, z, 2, fence));
			// The rim: tall dark posts, as if the wood had been painted over something standing.
			d.scatter(1.0, 3, (x, y, z) -> d.spike(x, y, z, 1.4, d.range(5, 12), 0, 0, rim));
		}
	}

	// content

	private static boolean sees(ServerPlayer player, Mob mob) {
		Vec3 to = mob.getEyePosition().subtract(player.getEyePosition()).normalize();
		return player.getLookAngle().dot(to) > 0.5 && player.hasLineOfSight(mob);
	}

	/** How far a point is from a line segment, on the flat. */
	private static double segment(Vec3 p, Vec3 a, Vec3 b) {
		Vec3 ab = b.subtract(a).multiply(1, 0, 1), ap = p.subtract(a).multiply(1, 0, 1);
		double len = ab.lengthSqr();
		double u = len < 1.0e-6 ? 0 : Math.max(0, Math.min(1, ap.dot(ab) / len));
		return ap.subtract(ab.scale(u)).length();
	}

	/** Swollen in the middle and squeezed at the rim. */
	private static void fit(Mob mob) {
		double t = share(mob.getX(), mob.getZ());
		double k = t < 0.35 ? 1 + 0.9 * (1 - t / 0.35) : t > 0.75 ? Math.max(0.55, 1 - (t - 0.75) * 1.8) : 1;
		AttributeInstance scale = mob.getAttribute(Attributes.SCALE);
		if (scale != null) {
			scale.addOrUpdateTransientModifier(new AttributeModifier(SIZE_ID, k - 1, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("spyhole_verge", "Verge Turf", 0.6, 0, "Cut on Saturdays by somebody who is not here to do it. It is still the right length.");
		kit.block("spyhole_tarmac", "Tarmac", 1.2, 0, "Black and patched and still warm in the one place the sun gets to.");
		kit.block("spyhole_kerb", "Kerbstone", 1.4, 0, "Grey, square and worn smooth at the corner where everybody turned.");
		kit.block("spyhole_rim_wood", "Rim Wood", 1.6, 0, "Dark, thick and painted over so many times it has no grain. It is the edge of the view.");
		kit.ore("spyhole_bulgestone", "Bulgestone", 0, -20, 140, 0, Items.CLAY_BALL, "It swells where you are looking. Take your eye off it and it settles.");
		kit.ore("spyhole_rimsilver", "Rimsilver", 1, -40, 120, 0, Items.IRON_NUGGET, "Pale and thin as the ring round a lens. It is only ever found at the edge of something.");
		kit.ore("spyhole_peepglass", "Peepglass", 2, -64, 40, 4, Items.AMETHYST_SHARD, "Glass ground to look through a door. It is clear, curved and a little warm from being held to an eye.");
		kit.ore("spyhole_chainbrass", "Chainbrass", 3, -64, 0, 1, Items.GOLD_NUGGET, "Brass drawn into links. The chain is not on it any more. The links remember being slid across.");
		kit.part("spyhole_visitors_lens", "The Visitor's Lens", Items.AMETHYST_SHARD, "A lens with a small figure standing in the middle of it. It is not a reflection.");

		kit.armour("spyhole_fisheye", "Fisheye", new String[] {"Lens Helm", "Door Chain", "Doorstep Trousers", "Kick Plates"}, 0xBFE0EA, 1.0,
				"A round lens for a helmet with the face swimming huge behind it. A door chain hangs across the chest in a long sag and a lens bulges at each shoulder. Brass plates guard the boots.", DEFENSE, 30, HEALTH, 30)
			.two("Wide Angle. +40 Defense and +20 Speed.", DEFENSE, 40, SPEED, 20)
			.four("On the Chain: when you are hit and have not been for ten seconds the chain goes across. What hit you is thrown back five blocks, slowed for three seconds and cut for 220.", STRENGTH, 35)
			.on(1, Kit.onHurt("On the Chain", 10, "With the whole set worn, a hit after ten quiet seconds throws the attacker back five blocks, slows it for three seconds and cuts it for 220.", (player, attacker) -> {
				if (Gear.setForm(player, "spyhole_fisheye") <= 0 || attacker == null) {
					return;
				}
				act.strike(player, attacker, 220);
				if (!Gear.resistsControl(attacker)) {
					Vec3 away = attacker.position().subtract(player.position()).multiply(1, 0, 1);
					if (away.lengthSqr() > 0.01) {
						away = away.normalize();
						attacker.setDeltaMovement(away.x * 1.6, 0.3, away.z * 1.6);
						attacker.needsSync = true;
					}
					Gear.slow(attacker, 60, 60);
				}
				Acts.sound(player, "block.chain.place", 1.4, 0.7);
				Sfx.burst(player.level(), player.position().add(0, 1, 0), ParticleTypes.ELECTRIC_SPARK, 12, 0.2);
			})).make();

		kit.gear("spyhole_letter_opener", "Letter Opener", ItemKind.SWORD, true, "As long as a forearm and as thin as a stamp. Everything it has opened was addressed to someone else.",
			List.of(Kit.click("Slit", 55, 7, "A line of light 12 blocks long opens in front of you. What is in it is cut for 230, and for 360 if it is more than seven blocks away.", player -> {
				Vec3 eye = player.getEyePosition(), look = player.getLookAngle(), from = eye.add(0, -0.4, 0), end = from.add(look.scale(12));
				Gear.along(player, from, end, 1.2).forEach(each -> act.strike(player, each, player.distanceTo(each) > 7 ? 360 : 230));
				Beam.fire(player.level(), from, end, new Beam.Options(GLASS, 0.1f, 8, false));
				Acts.sound(player, "block.iron_door.open", 1.0, 1.6);
			})), DAMAGE, 205, STRENGTH, 85, CRIT_DAMAGE, 50, SPEED, 8);
		kit.gear("spyhole_door_knocker", "Door Knocker", ItemKind.MACE, false, "A brass ring on a lion's head, made large. It was made to be heard in the back of the house.",
			List.of(Kit.click("Three Knocks", 55, 8, "Knocks three times on the spot you stand on. Circles 2.5, 4.5 and 6.5 blocks wide open half a second apart and each cuts what is in it for 170. The last throws it up.", player -> {
				Vec3 at = player.position();
				for (int i = 0; i < 3; i++) {
					boolean last = i == 2;
					int n = i;
					act.blast(player, at, BRASS, 2.5 + 2 * i, 8 + 10 * i, 170, hit -> {
						Acts.sound(player, "block.wooden_door.close", 1.4, 0.6 + 0.15 * n);
						if (last) {
							hit.forEach(each -> {
								if (!Gear.resistsControl(each)) {
									each.setDeltaMovement(0, 0.9, 0);
									each.needsSync = true;
								}
							});
						}
					});
				}
			})), DAMAGE, 240, STRENGTH, 100, DEFENSE, 25);
		kit.gear("spyhole_picket_pike", "Picket Pike", ItemKind.SPEAR, false, "A garden gate on a pole. It keeps in whatever it is closed on.",
			List.of(Kit.click("Keep Out", 60, 9, "A ring nine blocks wide closes on the spot you look at, up to 14 blocks away. A moment later everything in it is cut for 260 and pulled into the middle.", player -> {
				Vec3 at = Acts.aim(player, 14);
				act.blast(player, at, 0xDDD6C4, 4.5, 24, 260, hit -> hit.forEach(each -> {
					Vec3 in = at.subtract(each.position()).multiply(1, 0, 1);
					if (!Gear.resistsControl(each) && in.lengthSqr() > 0.04) {
						in = in.normalize();
						each.setDeltaMovement(in.x * 0.9, 0.25, in.z * 0.9);
						each.needsSync = true;
					}
				}));
				Acts.sound(player, "block.chain.place", 1.2, 1.2);
			})), DAMAGE, 178, STRENGTH, 85, SPEED, 10);
		kit.gear("spyhole_washing_line", "Washing Line", ItemKind.BOW, false, "Strung with a line that has had everyone's whites on it. The pegs are still on.",
			List.of(Kit.onHit("Peg Out", 6, "One arrow in every six seconds pegs what it hits: it is slowed by 80 percent for three seconds and cut for 150 more.", (player, target) -> {
				Gear.slow(target, 80, 60);
				act.strike(player, target, 150);
				Sfx.burst(player.level(), target.getBoundingBox().getCenter(), ParticleTypes.CLOUD, 8, 0.1);
				Acts.sound(target, "block.wooden_door.close", 1.0, 1.8);
			})), DAMAGE, 172, STRENGTH, 75, CRIT_CHANCE, 12);
		kit.gear("spyhole_magnifier", "Magnifier", ItemKind.STAFF, false, "A big glass on a pole. Anything that has had the light put on it is sorry.",
			List.of(Kit.click("Pinhole", 70, 12, "A bright spot closes down on the place you look at over six seconds, from nine blocks wide to three. What stands in it glows and is cut twice a second, for 80 then 130 then 210.", player -> {
				Vec3 at = Acts.aim(player, 18);
				double[] radius = {4.5, 3.0, 1.6};
				double[] damage = {80, 130, 210};
				for (int i = 0; i < 3; i++) {
					int n = i;
					Tasks.later(i * 40, () -> {
						Acts.patch(player, at, GLASS, radius[n], 40, each -> {
							act.strike(player, each, damage[n]);
							Acts.effect(each, MobEffects.GLOWING, 2, 1);
						});
						Sfx.circle(player.level(), at.add(0, 0.4, 0), radius[n], ParticleTypes.END_ROD, 30);
					});
				}
				Acts.sound(player, "block.beacon.activate", 1, 1.8);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "spyhole_kerb_pick", "Kerb Pick", "For lifting the edge of the pavement. Whatever is under it was put there to be walked over.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "spyhole_hedge_axe", "Hedge Axe", "Takes the hedge down to the height the neighbours agreed on.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "spyhole_verge_spade", "Verge Spade", "Square, for a straight edge. It does not do round.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "spyhole_edging_iron", "Edging Iron", "Cuts the line between the lawn and the path. The line stays cut.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "spyhole_drain_rod", "Drain Rod", "Jointed rods for clearing a drain. What bites has been down there a long time.", null, INTELLIGENCE, 20);

		kit.charm("spyhole_house_number", "House Number", Items.IRON_NUGGET, "A brass two. It was screwed to a door and the door has gone.",
			"While you are more than 600 blocks from the middle you have 40 more Speed and 60 more Defense.", player -> {
				if (Copies.of(player.level()) instanceof Spyhole && share(player.getX(), player.getZ()) > 0.6) {
					act.buff(player, "spyhole_house_number", 2.5, SPEED, 40, DEFENSE, 60);
				}
			}, DEFENSE, 20, HEALTH, 20);
		kit.charm("spyhole_bell_push", "Bell Push", Items.STONE_BUTTON, "It lights up when it is pressed. Nobody has heard it ring.",
			"Within 150 blocks of the middle you mend 2% of your health every five seconds.", player -> {
				if (Copies.of(player.level()) instanceof Spyhole && share(player.getX(), player.getZ()) < 0.15 && Acts.every(player, "spyhole_bell_push", 5)) {
					Acts.heal(player, 0.02);
				}
			}, HEALTH, 35, STRENGTH, 10);
		kit.food("spyhole_doorstep_milk", "Doorstep Milk", Items.HONEY_BOTTLE, "Left on the step at six. It is still cold, and it is still six.", "Drink",
			"Heals 30% of your health and gives 60 more Defense for 20 seconds.", 30, player -> {
				Acts.heal(player, 0.3);
				act.buff(player, "spyhole_doorstep_milk", 20, DEFENSE, 60);
			}, "minecraft:glass_bottle", 1, "minecraft:sugar", 1);
		kit.food("spyhole_biscuit_tin", "Biscuit Tin", Items.COOKIE, "Kept for visitors. The visitors were let in one at a time.", "Eat",
			"Heals 20% of your health and gives 40 more Strength and 40 more Speed for 25 seconds.", 35, player -> {
				Acts.heal(player, 0.2);
				act.buff(player, "spyhole_biscuit_tin", 25, STRENGTH, 40, SPEED, 40);
			}, "minecraft:wheat", 3, "minecraft:sugar", 1);
		kit.odd("spyhole_door_viewer", "Door Viewer", Items.SPYGLASS, "Taken out of its door. It still shows the other side, but only to one eye.",
			Kit.click("Look Out", 0, 25, "Everything within 40 blocks that is against you glows for eight seconds, behind walls as well.", player -> {
				Gear.nearby(player.level(), player.position(), 40, Gear.enemies(player)).forEach(each -> Acts.effect(each, MobEffects.GLOWING, 8, 1));
				Acts.sound(player, "block.iron_trapdoor.open", 1.0, 1.9);
			}));

		creatures(kit);
		site("spyhole_front_garden", "The Front Garden", 4, "spyhole_squinter", "spyhole_squinter", "spyhole_bystander");
		site("spyhole_postbox_corner", "The Postbox Corner", 3, "spyhole_bystander", "spyhole_bystander", "spyhole_squinter");
		site("spyhole_gate_row", "The Gate Row", 4, "spyhole_squinter", "spyhole_bystander", "spyhole_squinter");
		site("spyhole_bicycle", "The Bicycle", 3, "spyhole_bystander", "spyhole_squinter", "spyhole_bystander");
		// Subject, thin point and post are structures of their own: spyhole_the_lens, spyhole_open_eye, spyhole_post.
		kit.loot("spyhole_front_garden", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("spyhole_biscuit_tin", 1, 3, 0.6), Loot.rare("spyhole_house_number", 0.02));
		kit.loot("spyhole_postbox_corner", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("spyhole_doorstep_milk", 1, 3, 0.6), Loot.rare("spyhole_bell_push", 0.02));
		kit.loot("spyhole_gate_row", Loot.drop("minecraft:iron_ingot", 3, 9, 0.6), Loot.drop("spyhole_biscuit_tin", 1, 2, 0.5), Loot.drop("spyhole_doorstep_milk", 1, 2, 0.5));
		kit.loot("spyhole_bicycle", Loot.drop("minecraft:iron_nugget", 4, 12, 0.7), Loot.drop("spyhole_doorstep_milk", 1, 3, 0.6), Loot.drop("spyhole_biscuit_tin", 1, 2, 0.5), Loot.rare("spyhole_bell_push", 0.02));
		kit.loot("spyhole_doorstep", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("spyhole_biscuit_tin", 2, 4, 0.8));
		kit.loot("spyhole_the_lens", Loot.drop("spyhole_door_viewer", 1, 1, 1.0), Loot.drop("spyhole_biscuit_tin", 2, 4, 0.8));
		kit.loot("spyhole_open_eye", Loot.drop("minecraft:glass_bottle", 3, 8, 0.7));
		kit.loot("spyhole_post", Loot.drop("spyhole_biscuit_tin", 2, 4, 0.8), Loot.drop("spyhole_doorstep_milk", 1, 3, 0.7));

		if (!armed) {
			armed = true;
			// Ore dug near the rim comes out packed and drops twice.
			PlayerBlockBreakEvents.AFTER.register((world, player, pos, state, entity) -> {
				if (!(world instanceof ServerLevel level) || !(player instanceof ServerPlayer digger) || !(Copies.of(level) instanceof Spyhole)) {
					return;
				}
				String id = BuiltInRegistries.BLOCK.getKey(state.getBlock()).getPath();
				if (!id.startsWith("spyhole_") || !id.endsWith("_ore") || share(pos.getX(), pos.getZ()) < 0.55) {
					return;
				}
				Gathering.give(digger, CustomItems.stack("raw_" + id.substring(0, id.length() - 4), 1));
				Txt.actionBar(digger, "&7Packed tight. It came out twice.");
				Acts.sound(digger, "block.chain.place", 0.8, 1.4);
			});
			// A creature swollen in the middle was carrying more.
			ServerLivingEntityEvents.AFTER_DEATH.register((entity, source) -> {
				if (!(entity instanceof Mob mob) || !(source.getEntity() instanceof ServerPlayer killer) || !(Copies.of((ServerLevel) mob.level()) instanceof Spyhole)) {
					return;
				}
				MobProfile profile = Mobs.storedProfile(mob);
				if (profile == null || profile.typeId() == null || !profile.typeId().startsWith("spyhole_") || mob.getAttributeValue(Attributes.SCALE) < 1.4) {
					return;
				}
				Gathering.give(killer, CustomItems.stack("raw_spyhole_peepglass", 1 + mob.getRandom().nextInt(2)));
				Gathering.give(killer, CustomItems.stack("raw_spyhole_bulgestone", 1 + mob.getRandom().nextInt(2)));
				Txt.actionBar(killer, "&7It was swollen. It had been carrying more than it looked.");
			});
			ServerEntityEvents.ENTITY_LOAD.register((entity, level) -> {
				if (entity instanceof ArmorStand stand && stand.entityTags().contains(FIGURE)) {
					Tasks.later(1, stand::discard);
				}
			});
		}
	}

	private void creatures(Kit kit) {
		squinter = kit.creature(MobType.define("spyhole_squinter", EntityTypes.ZOMBIE).name("Squinter").hp(24).speed(0.7).drops(Loot.of(Loot.drop("raw_spyhole_peepglass", 1, 2, 0.4)))
			.every(20, Spyhole::fit).every(80, mob -> {
				// It shuts one eye and a line is drawn to you from the other. Step out of the line before it closes.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 16 && player.distanceToSqr(mob) < 484) {
					Vec3 from = mob.position(), way = com.civilcraft.slayer.Kit.flat(player.position().subtract(from)), to = from.add(way.scale(26));
					Telegraph.line((ServerLevel) mob.level(), from, to, 1.4, 30, GLASS).onFire(() -> {
						if (player.isAlive() && segment(player.position(), from, to) <= 1.2) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.07).knockback(0));
						}
					});
					Acts.sound(mob, "block.iron_trapdoor.open", 1.2, 1.8);
				}
			}), Look.suit("spyhole_squinter").withHead());
		bystander = kit.creature(MobType.define("spyhole_bystander", EntityTypes.ZOMBIE).name("Bystander").hp(22).speed(0.9).drops(Loot.of(Loot.drop("raw_spyhole_bulgestone", 1, 2, 0.4)))
			.every(20, Spyhole::fit).every(40, mob -> {
				// It stares and it is catching. Anyone who looks back at it within nine blocks cannot look away: they are slowed.
				((ServerLevel) mob.level()).players().forEach(player -> {
					if (player.isAlive() && !player.isSpectator() && player.distanceToSqr(mob) < 81 && sees(player, mob)) {
						Acts.effect(player, MobEffects.SLOWNESS, 1.5, 1);
					}
				});
			}), Look.suit("spyhole_bystander").withHead());
		caller = kit.creature(MobType.define("spyhole_caller", EntityTypes.VINDICATOR).name("Caller").hp(46).speed(1.0).scale(1.1).equip(EquipmentSlot.MAINHAND, "minecraft:iron_axe")
			.every(20, Spyhole::fit).every(10, mob -> {
				// It stands still while you look at it. Look away and it is nearer.
				if (!(mob.getTarget() instanceof ServerPlayer player)) {
					return;
				}
				double d = mob.distanceTo(player);
				if (d < 3 || d > 30) {
					return;
				}
				if (sees(player, mob)) {
					mob.getNavigation().stop();
					mob.setDeltaMovement(0, mob.getDeltaMovement().y, 0);
					mob.needsSync = true;
					return;
				}
				Vec3 way = com.civilcraft.slayer.Kit.flat(player.position().subtract(mob.position()));
				if (mob.level().noCollision(mob, mob.getBoundingBox().move(way.x * 2.2, 0, way.z * 2.2))) {
					mob.teleportTo(mob.getX() + way.x * 2.2, mob.getY(), mob.getZ() + way.z * 2.2);
				}
			}), Look.suit("spyhole_caller").withHead());
		local(squinter, 5);
		local(bystander, 6);
		hunter(caller);
		body = kit.creature(CopyBoss.body("spyhole_visitor", "The Visitor", EntityTypes.ZOMBIE, 2.2), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new TheVisitor(this, level, centre, participants);
	}

	/**
	 * The Visitor: whoever is on the doorstep. It is never seen walking. Look away and it is nearer, look back and it stands still. It can
	 * only be hurt from far off, where it is small: the farther the one who hits it, the more it takes. It knocks in rings, steps up to
	 * whoever is farthest and goes back to the door, draws the chain across, looks at everyone in turn with a circle that swells when
	 * they stand close and fills the middle of the floor with a circle too wide to be in.
	 */
	private static final class TheVisitor extends CopyBoss {
		private Body figure;
		private int bracket = -1;
		private int beat;
		private double floor;

		TheVisitor(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("spyhole_bell_push", 0.06), rare("spyhole_house_number", 0.06));
			selfMoving();
			move(knocks(), 1.6, 10);
			move(nearer(), 1.4, 14);
			move(lanes("Door Chain", BRASS, 1.8, 15, target -> {
				Vec3 from = boss().position(), way = com.civilcraft.slayer.Kit.flat(target.position().subtract(from));
				return List.of(from, from.add(way.scale(26)));
			}), 1.4, 9);
			move(peep(), 2.0, 14);
			move(wide(), 1.8, 13);
			move(circles("Come In", WOOD, 3.2, 16, Blk.of("cc:spyhole_rim_wood"), target -> {
				List<Vec3> spots = round(target.position(), 4, 4.5, boss().getRandom().nextDouble() * 6);
				spots.add(target.position());
				return spots;
			}).fromPhase(2), 1.6, 15);
			phase(0.6, () -> {
				say("&7Somebody else has come to the door to look.");
				call(squinter, 2, 9);
			});
			phase(0.3, () -> {
				say("&7It is nearer than it was. It is also nearer than that.");
				call(bystander, 2, 9);
			});
		}

		/** Three rings go out from where somebody stands, one after the other, with a gap between. */
		private Move knocks() {
			return Move.of("Three Knocks", (fight, target, windup) -> {
				Vec3 at = target.position();
				double[][] bands = {{0, 3}, {3.6, 6.6}, {7.2, 10.2}};
				for (int i = 0; i < bands.length; i++) {
					Telegraph mark = Telegraph.ring(level(), at, bands[i][0], bands[i][1], (int) windup + i * 14, GLASS);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(12), 0.6, at);
						Acts.sound(boss(), "block.wooden_door.close", 2, 0.5);
					});
				}
			});
		}

		/** It steps up to whoever is farthest. Nobody sees it walk. A few seconds on it is back at the door. */
		private Move nearer() {
			return Move.of("Nearer", (fight, target, windup) -> {
				List<ServerPlayer> who = present();
				if (who.isEmpty()) {
					return;
				}
				ServerPlayer far = who.stream().max(Comparator.comparingDouble(player -> player.distanceToSqr(boss()))).get();
				Vec3 from = far.position(), toward = boss().position().subtract(from).multiply(1, 0, 1);
				Vec3 spot = from.add(toward.lengthSqr() > 0.01 ? toward.normalize().scale(3.4) : new Vec3(3.4, 0, 0));
				Telegraph mark = Telegraph.circle(level(), spot, 3.2, (int) windup, GLASS);
				fight.mark(mark, () -> {
					boss().teleportTo(spot.x, from.y, spot.z);
					fight.hit(mark, pct(22), 0.9, spot);
					Sfx.burst(level(), spot.add(0, 1, 0), ParticleTypes.POOF, 14, 0.1);
					after(60, this::door);
				});
			});
		}

		private void door() {
			if (!boss().isAlive()) {
				return;
			}
			double a = boss().getRandom().nextDouble() * Math.PI * 2;
			Vec3 at = centre().add(Math.cos(a) * 17, 0, Math.sin(a) * 17);
			Sfx.burst(level(), boss().position().add(0, 1, 0), ParticleTypes.POOF, 14, 0.1);
			boss().teleportTo(at.x, floor, at.z);
		}

		/** Everybody is looked at. The circle under each is wider the nearer they stand to the Visitor. */
		private Move peep() {
			return Move.of("Peep", (fight, target, windup) -> {
				for (ServerPlayer player : present()) {
					Vec3 at = player.position();
					double r = Math.max(2.5, Math.min(8, 8 - 0.25 * player.distanceTo(boss())));
					Telegraph mark = Telegraph.circle(level(), at, r, (int) windup, BRASS);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(15), 0.5, at);
						Sfx.burst(level(), at.add(0, 1, 0), ParticleTypes.END_ROD, 10, 0.15);
					});
				}
			});
		}

		/** The middle of the floor swells. Stand at the rim of it. */
		private Move wide() {
			return Move.of("Wide Angle", (fight, target, windup) -> {
				Vec3 at = centre();
				Telegraph mark = Telegraph.circle(level(), at, 11.5, (int) windup, GLASS);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(24), 1.0, at);
					Acts.sound(boss(), "block.bell.use", 2.5, 0.5);
				});
			});
		}

		/** A hit is worth more the farther away it came from: the Visitor is small out there. */
		@Override
		protected void struck(Strike strike) {
			if (isBody(strike.victim()) && strike.player() != null) {
				double d = strike.player().distanceTo(boss());
				strike.multiply(Math.max(0.05, Math.min(1, (d - 6) / 12)));
			}
		}

		@Override
		protected void tickBody() {
			if (++beat < 70 || beat % 5 != 0 || !boss().isAlive()) {
				return;
			}
			if (beat == 70) {
				boss().setNoAi(true);
			}
			List<ServerPlayer> who = present();
			if (who.isEmpty()) {
				return;
			}
			ServerPlayer near = who.stream().min(Comparator.comparingDouble(player -> player.distanceToSqr(boss()))).get();
			double d = near.distanceTo(boss());
			int want = d < 7 ? 2 : d < 16 ? 1 : 0;
			if (want != bracket) {
				bracket = want;
				figure.stop();
				figure = figure(new double[] {0.7, 1.15, 1.8}[want]);
				figure.start();
			}
			face(near.position());
			if (casting() != null || stunned()) {
				return;
			}
			boolean watched = who.stream().anyMatch(player -> sees(player, boss()));
			if (!watched && d > 3.0) {
				Vec3 way = com.civilcraft.slayer.Kit.flat(near.position().subtract(boss().position()));
				boss().teleportTo(boss().getX() + way.x * 1.1, boss().getY(), boss().getZ() + way.z * 1.1);
			}
		}

		private Body figure(double k) {
			BlockState coat = Blk.of("gray_concrete"), trim = Blk.of("black_concrete"), skin = Blk.of("light_gray_concrete"), brass = Blk.of("gold_block"), glass = Blk.of("light_blue_stained_glass");
			return Body.on(boss())
				.block(trim, 0, 0, 0, (float) (1.1 * k), (float) (1.0 * k), (float) (0.7 * k))
				.block(coat, 0, 1.0 * k, 0, (float) (1.6 * k), (float) (2.2 * k), (float) (0.9 * k))
				.block(coat, -1.05 * k, 1.3 * k, 0, (float) (0.5 * k), (float) (2.0 * k), (float) (0.6 * k))
				.block(coat, 1.05 * k, 1.9 * k, 0.3 * k, (float) (0.5 * k), (float) (0.6 * k), (float) (1.2 * k))
				.block(skin, 0, 3.2 * k, 0, (float) (1.0 * k), (float) (1.1 * k), (float) (0.9 * k))
				.block(trim, 0, 4.25 * k, 0, (float) (1.4 * k), (float) (0.15 * k), (float) (1.4 * k))
				.block(trim, 0, 4.3 * k, 0, (float) (0.9 * k), (float) (0.8 * k), (float) (0.9 * k))
				.block(glass, 0.2 * k, 3.45 * k, 0.48 * k, (float) (0.5 * k), (float) (0.5 * k), (float) (0.1 * k))
				.block(brass, 0, 2.3 * k, 0.48 * k, (float) (1.6 * k), (float) (0.12 * k), (float) (0.1 * k))
				.block(brass, 1.2 * k, 2.8 * k, 0.55 * k, (float) (0.5 * k), (float) (0.5 * k), (float) (0.15 * k));
		}

		@Override
		protected void dress() {
			hideBody(boss());
			floor = boss().getY();
			figure = figure(0.7);
			figure.start();
			onCleanup(() -> figure.stop());
		}
	}
}
