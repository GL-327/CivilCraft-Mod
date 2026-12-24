package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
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
import java.util.List;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy F1, Nightlight. Subject: one night-light, plugged in and on, bulb low. It is always night under one low orange glow and
 * everything is the shape a thing makes in the dark of a bedroom: coats on hooks, chairs under clothes, heaps of washing, the
 * folds of a blanket. Lit, a shape is only what it is. The one thing only this copy does is light things: a lamp holds the ground
 * round it, stills every shape in its light and lets a lit shape be taken apart for cloth, wood and ore. Lamps burn down and
 * what they held gets up again.
 */
public final class Nightlight extends Copy {
	private static final String[] PARTS = {"blanket_folds", "hook_rows", "chair_heaps", "wardrobe_dark"};
	private static final Set<String> SHAPES = Set.of("nightlight_coatshape", "nightlight_chairshape", "nightlight_heap");
	private static final int GLOW = 0xE8802E;
	private static final int GREY = 0x3C4256;
	private static final double LAMP_RADIUS = 9;
	private static Acts acts;
	private static MobType coatshape;
	private static MobType chairshape;
	private static MobType heap;
	private static MobType body;

	public Nightlight() {
		super(Letter.F, 1, "Nightlight", 0xE0782C);
	}

	@Override
	public String subject() {
		return "one night-light, plugged in and on, bulb low";
	}

	@Override
	public String subjectPlace() {
		return "nightlight_the_light";
	}

	@Override
	public String thinPointPlace() {
		return "nightlight_the_gap";
	}

	@Override
	public String postPlace() {
		return "nightlight_post";
	}

	@Override
	public String arrival() {
		return "Reading: orange, low. Somebody said goodnight and left the door ajar.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:nightlight_floor", "cc:nightlight_quilt", "cc:nightlight_wardrobe");
	}

	@Override
	public String bossPlace() {
		return "nightlight_the_door";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Dark(seed);
	}

	// lamps

	/** One lit lamp: a lantern on the ground for a while, with a circle of light round it that stills every shape inside. */
	private static final class Lamp {
		final ServerLevel level;
		final BlockPos pos;
		final Vec3 at;
		final ServerPlayer owner;
		final double cut;
		final long born;
		final long until;
		boolean block;
		int paid;
		Tasks.Handle burn;

		Lamp(ServerLevel level, Vec3 at, int seconds, ServerPlayer owner, double cut) {
			this.level = level;
			this.at = at;
			this.pos = BlockPos.containing(at);
			this.owner = owner;
			this.cut = cut;
			this.born = Tasks.tick();
			this.until = born + seconds * 20L;
		}
	}

	private static final List<Lamp> LIT = new ArrayList<>();

	/** Whether any lamp's light reaches the point. */
	private static boolean lit(ServerLevel level, Vec3 at) {
		long now = Tasks.tick();
		for (Lamp lamp : LIT) {
			if (lamp.level == level && lamp.until > now && lamp.until - now < 20L * 3600 && lamp.at.distanceToSqr(at) <= LAMP_RADIUS * LAMP_RADIUS) {
				return true;
			}
		}
		return false;
	}

	/** Sets a lamp down. Everything within its light is held as it is until it burns out. A lit lamp pays a little of what the dark was keeping. */
	private static void light(ServerLevel level, Vec3 at, int seconds, ServerPlayer owner, double cut) {
		Lamp lamp = new Lamp(level, at, seconds, owner, cut);
		BlockPos under = lamp.pos.below();
		if (level.getBlockState(lamp.pos).isAir() && level.getBlockState(under).isFaceSturdy(level, under, Direction.UP)) {
			level.setBlockAndUpdate(lamp.pos, Blocks.LANTERN.defaultBlockState());
			lamp.block = true;
		}
		LIT.add(lamp);
		Acts.sound(level, at, "item.flintandsteel.use", 1.2, 0.8);
		lamp.burn = Tasks.every(20, () -> {
			long now = Tasks.tick();
			if (lamp.until <= now || lamp.block && !level.getBlockState(lamp.pos).is(Blocks.LANTERN)) {
				out(lamp);
				return;
			}
			Sfx.circle(level, at.add(0, 0.15, 0), LAMP_RADIUS, ParticleTypes.SMALL_FLAME, 20);
			if (lamp.cut > 0 && lamp.owner != null && acts != null) {
				Gear.nearby(level, at, LAMP_RADIUS, Gear.enemies(lamp.owner)).forEach(each -> acts.strike(lamp.owner, each, lamp.cut));
			}
			if ((now - lamp.born) / 600 > lamp.paid && lamp.paid < 3) {
				lamp.paid++;
				give(level, at.add(0, 0.6, 0), "raw_nightlight_nightglass", 1);
				Acts.sound(level, at, "block.amethyst_block.chime", 1, 0.8);
			}
		});
	}

	private static void out(Lamp lamp) {
		if (lamp.burn != null) {
			lamp.burn.cancel();
		}
		LIT.remove(lamp);
		if (lamp.block && lamp.level.getBlockState(lamp.pos).is(Blocks.LANTERN)) {
			lamp.level.setBlockAndUpdate(lamp.pos, Blocks.AIR.defaultBlockState());
		}
		Sfx.burst(lamp.level, lamp.at.add(0, 0.5, 0), ParticleTypes.SMOKE, 10, 0.1);
		Acts.sound(lamp.level, lamp.at, "block.fire.extinguish", 1, 0.9);
	}

	/** Puts out every lamp within the radius. */
	private static void snuff(ServerLevel level, Vec3 at, double radius) {
		for (Lamp lamp : new ArrayList<>(LIT)) {
			if (lamp.level == level && lamp.at.distanceToSqr(at) <= radius * radius) {
				out(lamp);
			}
		}
	}

	private static void give(ServerLevel level, Vec3 at, String item, int count) {
		ItemStack stack = Loot.resolve(item, count);
		if (stack != null) {
			level.addFreshEntity(new ItemEntity(level, at.x, at.y, at.z, stack));
		}
	}

	private static boolean isShape(LivingEntity each) {
		MobProfile profile = Mobs.storedProfile(each);
		return profile != null && profile.typeId() != null && SHAPES.contains(profile.typeId());
	}

	/** Takes a lit shape apart where it stands: cloth, wood or ore falls out and nothing gets up. */
	private static boolean apart(ServerPlayer player, LivingEntity each, int times) {
		MobProfile profile = Mobs.storedProfile(each);
		ServerLevel level = player.level();
		if (profile == null || profile.typeId() == null || !SHAPES.contains(profile.typeId()) || !lit(level, each.position())) {
			return false;
		}
		Vec3 at = each.position().add(0, 0.4, 0);
		int roll = level.getRandom().nextInt(3);
		switch (profile.typeId()) {
			case "nightlight_coatshape" -> {
				give(level, at, "minecraft:white_wool", (2 + roll) * times);
				give(level, at, "minecraft:string", (1 + roll) * times);
				if (roll == 2) {
					give(level, at, "raw_nightlight_hookbrass", times);
				}
			}
			case "nightlight_chairshape" -> {
				give(level, at, "minecraft:oak_planks", (3 + roll) * times);
				give(level, at, "minecraft:stick", (2 + roll) * times);
				if (roll == 2) {
					give(level, at, "raw_nightlight_shapestone", times);
				}
			}
			default -> {
				give(level, at, "minecraft:gray_wool", (3 + roll) * times);
				give(level, at, "raw_nightlight_shapestone", (1 + roll / 2) * times);
				give(level, at, "raw_nightlight_plugsilver", roll == 2 ? times : 0);
			}
		}
		acts.strike(player, each, 1_000_000);
		Sfx.burst(level, at, ParticleTypes.POOF, 14, 0.15);
		Acts.sound(level, at, "entity.sheep.shear", 1.2, 0.7);
		return true;
	}

	/** What every shape does every second: stand still in a lamp's light and get up in the dark. */
	private static void still(Mob mob) {
		if (!(mob.level() instanceof ServerLevel level)) {
			return;
		}
		boolean lit = lit(level, mob.position());
		boolean was = mob.entityTags().contains("nightlight_lit");
		if (lit) {
			if (!was) {
				mob.addTag("nightlight_lit");
				Acts.sound(mob, "block.wool.place", 1, 0.8);
			}
			mob.setNoAi(true);
			mob.setTarget(null);
			Sfx.burst(level, mob.position().add(0, 1.0, 0), ParticleTypes.WAX_ON, 1, 0.1);
		} else if (was) {
			mob.removeTag("nightlight_lit");
			mob.setNoAi(false);
			Acts.sound(mob, "block.wool.break", 1.2, 0.5);
		}
	}

	// the wrong moments

	/**
	 * Now and then the glow flickers and every shape that is not lit is a step closer, a voice from low down asks if it is on and a
	 * switch clicks and nothing changes. The only thing a player can do about any of it is carry a lamp.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		int roll = level.getRandom().nextInt(300);
		Vec3 here = player.position();
		if (roll == 0) {
			Acts.sound(player, "block.beacon.deactivate", 0.8, 1.7);
			Gear.nearby(level, here, 30, each -> isShape(each) && !lit(level, each.position())).forEach(each -> {
				Vec3 way = here.subtract(each.position());
				if (way.lengthSqr() > 4) {
					way = way.normalize();
					each.setDeltaMovement(way.x * 0.5, 0.12, way.z * 0.5);
					each.needsSync = true;
				}
			});
		} else if (roll == 1) {
			Txt.actionBar(player, "&8\"is it on?\"");
			Tasks.later(40, () -> Acts.sound(level, here.add(0, 0.2, 0), "block.lever.click", 1.0, 0.8));
		} else if (roll == 2 && !lit(level, here)) {
			Acts.sound(level, here.add(level.getRandom().nextGaussian() * 4, 0, level.getRandom().nextGaussian() * 4), "entity.horse.breathe", 1.0, 0.5);
		}
	}

	// land

	/**
	 * Four kinds of ground in cells about 220 blocks across. Blanket folds are long hills of quilt with a stitched seam. Hook rows are
	 * a dark floor with low rails and tall coats on them. Chair heaps are mounds of clothes with tunnels under them. Wardrobes are
	 * sheer boxes of dark wood up to 90 blocks high, each with a passage through it and panels on every face.
	 */
	private static final class Dark extends Land {
		private static final int BASE = 76;
		private static final int CELL = 220;
		private final BlockState floor = b("cc:nightlight_floor"), quilt = b("cc:nightlight_quilt"), wood = b("cc:nightlight_wardrobe"), bed = b("bedrock"), air = b("air"),
			panel = b("dark_oak_planks"), pillow = b("light_gray_wool"), cloth = b("gray_wool"), blue = b("blue_wool"), darkcloth = b("black_wool"), button = b("white_concrete"),
			brass = b("copper_block"), seat = b("spruce_planks"), leg = b("stripped_spruce_log[axis=y]"), hatbox = b("brown_concrete"), strap = b("red_wool"), sock = b("white_wool");

		Dark(long seed) {
			super(seed);
		}

		@Override
		public int seaLevel() {
			return BASE - 20;
		}

		/** Everything one column needs to know about the ground there. */
		private final class Here {
			int kind;
			int top;
			boolean seam;
			boolean rail;
			boolean box;
			boolean face;
			boolean along;
			double edge;
			int corridor = Integer.MIN_VALUE;

			Here(int x, int z) {
				Noise.Cell cell = Noise.cell(seed ^ 1, x, z, CELL);
				kind = (int) (cell.roll(1) * 4);
				double blend = Noise.step(2, 46, cell.edge());
				double own;
				switch (kind) {
					case 0 -> {
						double a = cell.roll(3) * Math.PI, u = x * Math.cos(a) + z * Math.sin(a);
						double wave = 0.5 + 0.5 * Math.sin(u / (9 + 4 * cell.roll(4)) + 2.5 * Noise.at(seed ^ 7, x, z, 60));
						double sheet = 0.55 + 0.45 * Noise.at(seed ^ 8, x, z, 90);
						own = BASE + 5 + 34 * Math.pow(wave, 1.6) * sheet;
						seam = Math.floorMod(Math.round(u), 44) == 0;
					}
					case 1 -> {
						own = BASE + 1;
						if (Math.floorMod(z, 36) < 3 && Math.floorMod(x, 60) >= 8) {
							own = BASE + 3;
							rail = true;
						}
					}
					case 2 -> own = BASE + 2 + 26 * Math.pow(Math.max(0, 0.5 + 0.5 * Noise.layers(seed ^ 21, x, z, 70, 3)), 1.8) + 2 * Noise.at(seed ^ 22, x, z, 12);
					default -> {
						Noise.Cell w = Noise.cell(seed ^ 31, x, z, 90);
						double half = 16 + w.roll(3) * 12, d = Math.max(Math.abs(x - w.x()), Math.abs(z - w.z()));
						own = BASE + 2 + 3 * Noise.at(seed ^ 33, x, z, 20);
						if (w.roll(1) < 0.7 && d <= half) {
							own = BASE + 2 + (28 + w.roll(2) * 62) * blend;
							box = blend > 0.35;
							face = box && d > half - 2;
							along = Math.abs(x - w.x()) > Math.abs(z - w.z());
							edge = d;
							boolean throughX = w.roll(4) < 0.5;
							double across = throughX ? Math.abs(z - w.z()) : Math.abs(x - w.x());
							if (box && w.roll(5) < 0.8 && across < 3.5) {
								corridor = BASE + 11;
							}
						}
					}
				}
				top = (int) Math.round(Noise.mix(BASE, own, kind == 3 ? 1 : blend));
			}
		}

		@Override
		public int surface(int x, int z) {
			return new Here(x, z).top;
		}

		@Override
		public int biome(int x, int z) {
			return (int) (Noise.cell(seed ^ 1, x, z, CELL).roll(1) * 4);
		}

		@Override
		public void column(Column c) {
			Here h = new Here(c.x, c.z);
			int top = h.top;
			c.set(c.minY, bed);
			c.fill(c.minY + 1, top, floor);
			for (int y = c.minY + 2; y < top - 3; y++) {
				if (Math.floorMod(y * 2 + (int) (c.x * 0.2 + c.z * 0.13), 29) < 3) {
					c.set(y, wood);
				} else if (Math.floorMod(y * 3 + c.z, 37) == 0) {
					c.set(y, quilt);
				}
			}
			switch (h.kind) {
				case 0 -> {
					c.fill(top - 3, top - 1, quilt);
					c.set(top, h.seam ? floor : Math.floorMod(c.x + c.z, 16) == 0 ? floor : quilt);
				}
				case 1 -> {
					c.fill(top - 2, top - 1, floor);
					c.set(top, h.rail ? wood : (c.x / 4 + c.z / 4) % 2 == 0 ? floor : quilt);
				}
				case 2 -> {
					for (int y = -40; y < top - 8; y += 4) {
						double a = Noise.at(seed ^ 41, c.x, y, c.z, 40), q = Noise.at(seed ^ 42, c.x, y, c.z, 40);
						if (Math.abs(a) < 0.06 && Math.abs(q) < 0.06) {
							c.fill(y, y + 3, air);
						}
					}
					c.fill(top - 3, top - 1, quilt);
					c.set(top, Noise.at(seed ^ 43, c.x, c.z, 16) > 0.2 ? pillow : quilt);
				}
				default -> {
					if (h.box) {
						int along = h.along ? c.z : c.x;
						if (h.face) {
							for (int y = BASE; y <= top; y++) {
								c.set(y, Math.floorMod(along, 14) < 2 || Math.floorMod(y, 12) == 0 ? panel : wood);
							}
						} else {
							c.fill(top - 3, top, wood);
						}
						c.set(top, h.face ? panel : wood);
						if (h.corridor != Integer.MIN_VALUE) {
							c.fill(BASE + 3, h.corridor, air);
						}
					} else {
						c.fill(top - 3, top - 1, floor);
						c.set(top, floor);
					}
				}
			}
		}

		@Override
		public void dress(Dresser d) {
			// Hook rows: tall coats standing on the rails, some with a hat on the hook, a few with the hook alone.
			for (int z = d.z0; z < d.z0 + 16; z++) {
				if (Math.floorMod(z, 36) != 1) {
					continue;
				}
				for (int x = d.x0; x < d.x0 + 16; x++) {
					if (Math.floorMod(x, 15) != 4 || biome(x, z) != 1 || Math.floorMod(x, 60) < 8) {
						continue;
					}
					long roll = Noise.hash(seed ^ 61, x, z);
					int y = d.top(x, z) + 1;
					BlockState tone = Noise.unit(roll) < 0.4 ? cloth : Noise.unit(roll) < 0.7 ? blue : darkcloth;
					d.whole(x, y, z, (px, py, pz) -> {
						d.blob(px, py + 7, pz, 2.4, 7.5, 1.7, 0.15, false, tone);
						d.blob(px, py + 13.5, pz, 3.3, 1.7, 1.8, 0.1, false, tone);
						d.blob(px, py + 15, pz, 1.9, 1.2, 1.9, 0.2, false, darkcloth);
						d.beam(px - 3, py + 13, pz, px - 3.6, py + 4, pz, 1.0, 0.8, tone);
						d.beam(px + 3, py + 13, pz, px + 3.6, py + 4, pz, 1.0, 0.8, tone);
						d.post(px, py + 16, pz, 2, brass);
						d.set(px + 1, py + 17, pz, brass);
						if (Noise.unit(Noise.mix(roll + 1)) < 0.5) {
							d.disc(px, py + 18, pz, 3.2, false, darkcloth);
							d.blob(px, py + 19, pz, 1.8, 1.2, 1.8, 0.2, false, darkcloth);
						}
					});
				}
			}
			// Blanket folds: pillows, and buttons as big as tables.
			d.scatter(0.5, 0, (x, y, z) -> d.blob(x, y + 1, z, d.range(4.0, 8.0), d.range(2.0, 4.0), d.range(3.0, 6.0), 0.3, false, pillow));
			d.scatter(0.3, 0, (x, y, z) -> {
				double r = d.range(3.0, 5.0);
				d.disc(x, y, z, r, false, button);
				d.disc(x, y + 1, z, r - 0.8, false, button);
				for (int i = 0; i < 4; i++) {
					double a = Math.PI / 2 * i + 0.7;
					d.set((int) Math.round(x + Math.cos(a) * r * 0.35), y + 1, (int) Math.round(z + Math.sin(a) * r * 0.35), darkcloth);
				}
			});
			// Chair heaps: a chair crouching under clothes, and heaps of washing with a back like a dog's.
			d.scatter(0.3, 2, (x, y, z) -> {
				for (int dx = -3; dx <= 3; dx += 6) {
					for (int dz = -3; dz <= 3; dz += 6) {
						d.post(x + dx, y, z + dz, 7, leg);
					}
				}
				d.disc(x, y + 7, z, 4.5, false, seat);
				d.post(x - 3, y + 8, z - 3, 8, leg);
				d.post(x + 3, y + 8, z - 3, 8, leg);
				d.beam(x - 3, y + 15, z - 3, x + 3, y + 15, z - 3, 0.9, 0.9, seat);
				d.blob(x, y + 10, z - 1, 4.2, 3.2, 3.8, 0.3, false, Noise.unit(Noise.hash(seed ^ 62, x, z)) < 0.5 ? cloth : strap);
				d.beam(x + 4, y + 9, z, x + 5, y + 3, z, 1.2, 0.8, cloth);
			});
			d.scatter(0.6, 2, (x, y, z) -> {
				d.blob(x, y + 2, z, 6, 3.8, 4.5, 0.3, false, sock);
				d.blob(x + 1.5, y + 5, z, 3.5, 2.2, 2.0, 0.3, false, cloth);
				d.blob(x - 5.5, y + 3, z, 2, 1.8, 1.6, 0.3, false, sock);
			});
			// Wardrobes: hat boxes and a lost shoe on the roof of each.
			d.scatter(0.5, 3, (x, y, z) -> d.blob(x, y + 2, z, 3, 2.6, 3, 0.2, false, hatbox));
			d.scatter(0.3, 3, (x, y, z) -> {
				d.blob(x, y + 1, z, 2.5, 1.4, 1.2, 0.2, false, darkcloth);
				d.blob(x + 3, y + 1, z + 1, 2.5, 1.4, 1.2, 0.2, false, darkcloth);
			});
		}
	}

	// content

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("nightlight_floor", "Nightroom Carpet", 1.0, 0, "Dark and short in the pile. Every room has one. It is cold where it has been stood on.");
		kit.block("nightlight_quilt", "Quilted Fold", 0.6, 0, "A square of a blanket, stitched in diamonds. The stitching is warm.");
		kit.block("nightlight_wardrobe", "Wardrobe Wood", 1.6, 0, "Dark and polished. The door of it will not shut and nothing in it has been hung up.");
		kit.ore("nightlight_nightglass", "Nightglass", 0, -20, 140, 4, Items.AMETHYST_SHARD, "Glass that holds on to the last of the light. It is faintly blue in the dark and it ticks as it cools.");
		kit.ore("nightlight_shapestone", "Shapestone", 1, -40, 120, 0, Items.FLINT, "Stone with the outline of something in it. Break it and the outline stays in your hand.");
		kit.ore("nightlight_hookbrass", "Hookbrass", 2, -64, 60, 0, Items.COPPER_INGOT, "Brass that has been bent into a hook and kept the bend. It has never been hung from.");
		kit.ore("nightlight_plugsilver", "Plugsilver", 3, -64, 0, 2, Items.IRON_NUGGET, "Two bright prongs in a block of grey. It is warm and it hums a little and nobody has found the wall.");
		kit.part("nightlight_hat", "Hat from the Hook", Items.LEATHER, "The hat that hung over the coat. It is still the shape of a head.");

		kit.armour("nightlight_longcoat", "Longcoat", new String[] {"Hat Brim", "Collar Up", "Coat Hem", "Door Slippers"}, 0x3C4256, 1.0,
				"A long coat with the collar up and a brim over nothing. The hook of a hanger shows above the shoulders. In the dark it is only a coat.", INTELLIGENCE, 60, SPEED, 10)
			.two("Hung up. +60 Defense and +30 Intelligence.", DEFENSE, 60, INTELLIGENCE, 30)
			.four("Pilot Light: when you are hit and have not been for twelve seconds a lamp lights at your feet for eight seconds. Everything in its light is cut for 160. While no lamp lights you and you stand still every shape within twelve blocks that was hunting you forgets you.", STRENGTH, 40)
			.always(player -> {
				ServerLevel level = player.level();
				if (!lit(level, player.position()) && player.getDeltaMovement().horizontalDistanceSqr() < 0.0006) {
					Gear.nearby(level, player.position(), 12, each -> each instanceof Mob mob && mob.getTarget() == player && isShape(each)).forEach(each -> ((Mob) each).setTarget(null));
				}
			})
			.on(1, Kit.onHurt("Pilot Light", 12, "With the whole set worn, a hit after twelve quiet seconds lights a lamp at your feet for eight seconds and cuts everything in it for 160.", (player, attacker) -> {
				if (Gear.setForm(player, "nightlight_longcoat") <= 0) {
					return;
				}
				light(player.level(), player.position(), 8, player, 160);
			})).winged().make();

		kit.gear("nightlight_hanger", "Wire Hanger", ItemKind.SWORD, true, "A coat hanger, straightened and bent again into the shape of an apology. It still holds a coat.",
			List.of(Kit.click("Hang Up", 60, 9, "Hooks the enemy you look at up to fourteen blocks away and drags it to your feet. It is cut for 280. A lit shape is taken apart as it lands.", player -> {
				LivingEntity mark = Gear.aimedEnemy(player, 14);
				if (mark == null) {
					return;
				}
				Sfx.line(player.level(), player.position().add(0, 1.3, 0), mark.position().add(0, 1, 0), ParticleTypes.CRIT, 0.5);
				Acts.sound(player, "block.chain.hit", 1.2, 0.9);
				if (apart(player, mark, 1)) {
					return;
				}
				act.strike(player, mark, 280);
				if (!Gear.resistsControl(mark)) {
					Vec3 way = player.position().subtract(mark.position()).normalize();
					mark.setDeltaMovement(way.x * 1.3, 0.3, way.z * 1.3);
					mark.needsSync = true;
				}
			})), DAMAGE, 205, STRENGTH, 80, CRIT_DAMAGE, 50, SPEED, 8);
		kit.gear("nightlight_ripper", "Seam Ripper", ItemKind.DAGGER, false, "A little fork with a red ball on the point. It has undone more than it has ever been asked to.",
			List.of(Kit.onHit("Unpick", 0, "Every hit on a shape that is lit takes it apart at once. It falls to cloth, wood or ore.", (player, target) -> apart(player, target, 1))),
			DAMAGE, 150, STRENGTH, 70, CRIT_CHANCE, 22, CRIT_DAMAGE, 60, SPEED, 12);
		kit.gear("nightlight_curtain_pole", "Curtain Pole", ItemKind.SPEAR, false, "The pole came off its brackets with the curtain still on it. The curtain is the colour of the wall behind it.",
			List.of(Kit.click("Draw the Curtain", 45, 8, "A long sweep twelve blocks ahead. Everything in it is cut for 230 and slowed by 40% for three seconds.", player -> {
				Vec3 from = player.position().add(0, 1, 0), way = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				Vec3 to = from.add(way.scale(12));
				Gear.along(player, from, to, 1.4).forEach(each -> {
					act.strike(player, each, 230);
					Gear.slow(each, 40, 60);
				});
				Sfx.line(player.level(), from, to, ParticleTypes.CLOUD, 0.6);
				Acts.sound(player, "block.wool.hit", 1.4, 0.6);
			})), DAMAGE, 180, STRENGTH, 85, SPEED, 10);
		kit.gear("nightlight_standard_lamp", "Standard Lamp", ItemKind.STAFF, false, "A floor lamp with the shade skewed. It is the only one in the house that works and it is not plugged in.",
			List.of(Kit.click("Switch On", 70, 14, "A lamp lights where you look and burns for twenty seconds, nine blocks out. Every shape in its light stands still. Whatever else stands in it is cut for 80 every second.", player -> {
				Vec3 at = Acts.aim(player, 16);
				light(player.level(), at, 20, player, 80);
			})), DAMAGE, 84, INTELLIGENCE, 224);
		kit.gear("nightlight_doorstop", "Doorstop", ItemKind.MACE, false, "A rubber wedge on a handle. It has held the door for years. It was never the door that wanted to open.",
			List.of(Kit.click("Prop Open", 50, 10, "A slam. Everything within four and a half blocks is cut for 270 and held almost still for two seconds.", player -> {
				Vec3 at = player.position();
				act.blast(player, at, GLOW, 4.5, 6, 270, hit -> hit.forEach(each -> Gear.slow(each, 90, 40)));
				Acts.sound(player, "block.anvil.land", 1.0, 0.7);
			})), DAMAGE, 230, STRENGTH, 100, DEFENSE, 30);

		kit.tool(ItemKind.PICKAXE, "nightlight_slat_pick", "Slat Pick", "A bed slat with a nail in it. It goes through a wall like the wall is not there.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "nightlight_wardrobe_axe", "Wardrobe Axe", "For the day the door will not shut. Heavy and cheerful about it.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "nightlight_dustpan", "Dustpan", "It does not come with the brush. The brush is somewhere that is not this one.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "nightlight_peg_rake", "Peg Rake", "A row of coat pegs on a stick. It combs the ground the way a hand combs a fringe.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "nightlight_reel_rod", "Cotton Reel Rod", "A cotton reel, a needle and a very long dark. What bites was already looking.", null, INTELLIGENCE, 20);

		kit.charm("nightlight_spare_bulb", "Spare Bulb", Items.GLOWSTONE_DUST, "In the drawer with the batteries that no longer fit anything.",
			"While a lamp lights you, you mend 2% of your health every five seconds.", player -> {
				if (lit(player.level(), player.position()) && Acts.every(player, "nightlight_spare_bulb", 5)) {
					Acts.heal(player, 0.02);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("nightlight_draught_snake", "Draught Snake", Items.STRING, "A long sock of sand that lies along the bottom of a door. It keeps one thing out and does not say which.",
			"While you sneak you have 90 more Defense.", player -> {
				if (player.isShiftKeyDown()) {
					act.buff(player, "nightlight_draught_snake", 1, DEFENSE, 90);
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("nightlight_candle_end", "Candle End", Items.BLAZE_POWDER, "The last inch of a birthday candle. It is not for blowing out.", "Light",
			"Sets a lamp down where you stand. It burns for ninety seconds, nine blocks out. Every shape in its light stands still. Uses one.", 2, player -> {
				light(player.level(), player.position(), 90, player, 0);
			}, "minecraft:honeycomb", 1, "minecraft:string", 1);
		kit.food("nightlight_warm_milk", "Warm Milk", Items.HONEY_BOTTLE, "A cup left on the landing. It was hot when it was left.", "Drink",
			"Heals 30% of your health. Every shape within eight blocks forgets you for ten seconds.", 40, player -> {
				Acts.heal(player, 0.3);
				Gear.nearby(player.level(), player.position(), 8, each -> each instanceof Mob mob && mob.getTarget() == player).forEach(each -> ((Mob) each).setTarget(null));
				act.buff(player, "nightlight_warm_milk", 10, SPEED, 30);
			}, "minecraft:sugar", 1, "minecraft:glass_bottle", 1);
		kit.food("nightlight_biscuit", "Midnight Biscuit", Items.COOKIE, "One plain biscuit. The tin it came from is nowhere in the house.", "Eat",
			"Heals 15% of your health and gives 50 more Speed for 20 seconds.", 25, player -> {
				Acts.heal(player, 0.15);
				act.buff(player, "nightlight_biscuit", 20, SPEED, 50);
			}, "minecraft:wheat", 1, "minecraft:cocoa_beans", 1);
		kit.odd("nightlight_flat_key", "Flat Pack Key", Items.COPPER_INGOT, "Fits every screw in the house. Nothing in the house comes with instructions.",
			Kit.click("Take Apart", 50, 20, "Every shape lit by a lamp within nine blocks of you is taken apart at once. The cloth, wood and ore that falls out is doubled.", player -> {
				List<LivingEntity> shapes = Gear.nearby(player.level(), player.position(), 9, Gear.enemies(player));
				int count = 0;
				for (LivingEntity each : shapes) {
					if (apart(player, each, 2)) {
						count++;
					}
				}
				Acts.sound(player, "item.mace.smash_ground", 1.0, count > 0 ? 1.2 : 0.6);
			}));

		creatures(kit);
		site("nightlight_coat_rail", "The Coat Rail", 4, "nightlight_coatshape", "nightlight_coatshape", "nightlight_chairshape");
		site("nightlight_dresser", "The Dresser", 3, "nightlight_chairshape", "nightlight_heap", "nightlight_coatshape");
		site("nightlight_cot", "The Cot", 3, "nightlight_heap", "nightlight_chairshape", "nightlight_heap");
		kit.loot("nightlight_coat_rail", Loot.drop("nightlight_candle_end", 2, 5, 0.8), Loot.drop("nightlight_biscuit", 1, 3, 0.6), Loot.rare("nightlight_draught_snake", 0.02));
		kit.loot("nightlight_dresser", Loot.drop("minecraft:string", 3, 8, 0.7), Loot.drop("nightlight_warm_milk", 1, 2, 0.5), Loot.rare("nightlight_spare_bulb", 0.02));
		kit.loot("nightlight_cot", Loot.drop("nightlight_warm_milk", 1, 3, 0.7), Loot.drop("minecraft:white_wool", 3, 9, 0.7), Loot.rare("nightlight_draught_snake", 0.02));
		// What lies at the end of a climb: on top of a door, behind an eye, in the last hat.
		kit.loot("nightlight_high", Loot.drop("nightlight_candle_end", 4, 8, 1.0), Loot.drop("nightlight_biscuit", 2, 5, 0.9), Loot.drop("raw_nightlight_plugsilver", 2, 5, 0.8), Loot.drop("raw_nightlight_nightglass", 2, 6, 0.8),
			Loot.rare("nightlight_spare_bulb", 0.06), Loot.rare("nightlight_draught_snake", 0.06));
		kit.loot("nightlight_the_door", Loot.drop("nightlight_candle_end", 6, 10, 1.0), Loot.drop("nightlight_warm_milk", 2, 4, 0.8));
		kit.loot("nightlight_the_light", Loot.drop("nightlight_candle_end", 3, 6, 1.0), Loot.drop("nightlight_biscuit", 2, 4, 0.8));
		kit.loot("nightlight_the_gap", Loot.drop("minecraft:string", 3, 8, 0.7));
		kit.loot("nightlight_post", Loot.drop("nightlight_candle_end", 3, 6, 0.9), Loot.drop("nightlight_warm_milk", 1, 3, 0.7));
	}

	private void creatures(Kit kit) {
		coatshape = kit.creature(MobType.define("nightlight_coatshape", EntityTypes.ZOMBIE).name("Hooked Coat").hp(26).speed(0.85).every(20, Nightlight::still).every(60, mob -> {
			// It reaches for where you will be and drapes over it. Step out before the cloth lands.
			if (!mob.entityTags().contains("nightlight_lit") && mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 144) {
				Vec3 at = player.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 3, 30, GREY).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 3) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.06).knockback(0));
					}
				});
				Acts.sound(mob, "block.wool.fall", 1.2, 0.6);
			}
		}), Look.suit("nightlight_coatshape").withHead());
		chairshape = kit.creature(MobType.define("nightlight_chairshape", EntityTypes.ZOMBIE).name("Clothes Chair").hp(22).speed(0.7).scale(0.85).every(20, Nightlight::still).every(60, mob -> {
			// It crouches and then it is across the room. It does not seem to have moved in between.
			if (!mob.entityTags().contains("nightlight_lit") && mob.getTarget() != null) {
				double gap = mob.distanceTo(mob.getTarget());
				if (gap > 4 && gap < 14 && mob.getRandom().nextInt(2) == 0) {
					Vec3 way = mob.getTarget().position().subtract(mob.position()).normalize();
					mob.setDeltaMovement(way.x * 1.1, 0.4, way.z * 1.1);
					mob.needsSync = true;
					Acts.sound(mob, "entity.wolf.growl", 0.8, 0.5);
				}
			}
		}), Look.suit("nightlight_chairshape").withHead());
		heap = kit.creature(MobType.define("nightlight_heap", EntityTypes.VINDICATOR).name("Washing Heap").hp(44).speed(1.0).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:stick").every(20, Nightlight::still).every(60, mob -> {
				// It is breathing when you stand by it in the dark. When it finds you it lies across the spot you stand on.
				boolean lit = mob.entityTags().contains("nightlight_lit");
				if (!lit && mob.getRandom().nextInt(3) == 0) {
					Acts.sound(mob, "entity.horse.breathe", 0.8, 0.5);
				}
				if (!lit && mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 9 && player.distanceToSqr(mob) < 196) {
					Vec3 at = player.position();
					Telegraph.circle((ServerLevel) mob.level(), at, 2.8, 40, GREY).onFire(() -> {
						if (player.isAlive() && player.position().distanceTo(at) <= 2.8) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.09).knockback(0));
							Acts.effect(player, MobEffects.SLOWNESS, 3, 1);
						}
					});
				}
			}), Look.suit("nightlight_heap").withHead());
		local(coatshape, 6);
		local(chairshape, 4);
		hunter(heap);
		body = kit.creature(CopyBoss.body("nightlight_door_coat", "The Coat on the Door", EntityTypes.ZOMBIE, 2.8), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new TheCoat(this, level, centre, participants);
	}

	/**
	 * The Coat on the Door. Lit, it hangs still and can be hurt. Dark, it comes off the door, walks, goes straight through whoever is in
	 * the way and nothing touches it. It puts the lamps out with a draught, pulls the farthest person to its hook and in the second
	 * half calls the shapes back. The fight is keeping it lit while somebody hits it.
	 */
	private static final class TheCoat extends CopyBoss {
		private boolean wasLit;
		private int told;

		TheCoat(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("nightlight_flat_key", 0.06), rare("nightlight_spare_bulb", 0.06));
			basicAttack(pct(8), 1.8);
			move(lanes("Sleeve", GREY, 2.6, 14, target -> {
				Vec3 way = com.civilcraft.slayer.Kit.flat(target.position().subtract(boss().position()));
				return List.of(boss().position(), boss().position().add(way.scale(26)));
			}), 1.4, 9);
			move(draught(), 1.8, 16);
			move(hangUp(), 1.5, 12);
			move(walkThrough().when(fight -> !lit()), 1.6, 13);
			move(circles("Pockets", GLOW, 3.0, 12, Blk.of("minecraft:gray_wool"), target -> {
				List<Vec3> spots = round(target.position(), 4, 4.5, boss().getRandom().nextDouble() * 6);
				spots.add(target.position());
				return spots;
			}), 1.4, 10);
			move(overcoat().fromPhase(2), 2.0, 24);
			phase(0.6, () -> {
				say("&7The hat slips on the hook. Something low gets up in the dark.");
				call(chairshape, 2, 9);
			});
			phase(0.3, () -> {
				say("&7The coat has stopped waiting to be lit.");
				call(coatshape, 3, 9);
			});
		}

		private boolean lit() {
			return Nightlight.lit(level(), boss().position());
		}

		@Override
		public void giveIn(ServerPlayer player) {
			light(level(), boss().position().add(2, 0, 0), 20, player, 0);
		}

		@Override
		protected double damageTakenScale() {
			return lit() ? 1 : 0;
		}

		@Override
		protected void tickBody() {
			boolean now = lit();
			if (now != wasLit) {
				wasLit = now;
				say(now ? "&6The coat hangs still in the light." : "&8Dark. The coat comes off the door.");
				Acts.sound(boss(), now ? "block.wool.place" : "block.wool.break", 2, 0.5);
			}
			if (now) {
				boss().getNavigation().stop();
				Vec3 was = boss().getDeltaMovement();
				boss().setDeltaMovement(0, Math.min(was.y, 0), 0);
			} else if (told++ % 100 == 0) {
				Sfx.burst(level(), boss().position().add(0, 2, 0), ParticleTypes.SMOKE, 6, 0.3);
			}
		}

		private ServerPlayer farthest() {
			ServerPlayer far = null;
			for (ServerPlayer player : present()) {
				if (far == null || player.distanceToSqr(boss()) > far.distanceToSqr(boss())) {
					far = player;
				}
			}
			return far;
		}

		/** A cold ring goes out from the door and then every lamp within thirty blocks is out. */
		private Move draught() {
			return Move.of("Draught", (fight, target, windup) -> {
				Vec3 at = boss().position();
				Telegraph mark = Telegraph.ring(level(), at, 5, 20, windup, GREY);
				Acts.sound(boss(), "block.portal.ambient", 2, 0.5);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(13), 0.8, at);
					Nightlight.snuff(level(), at, 30);
					say("&8Somebody has left the door open. Every light is out.");
				});
			});
		}

		/** The hook takes the one who is farthest away and brings them in. */
		private Move hangUp() {
			return Move.of("Hang Up", (fight, target, windup) -> {
				ServerPlayer far = farthest();
				if (far == null) {
					return;
				}
				Vec3 at = far.position();
				Telegraph mark = Telegraph.circle(level(), at, 3.0, windup, GLOW);
				Acts.sound(boss(), "block.chain.place", 2, 0.6);
				fight.mark(mark, () -> {
					Vec3 to = boss().position();
					for (ServerPlayer hit : fight.hit(mark, pct(11), 0, at)) {
						Vec3 way = to.subtract(hit.position()).normalize();
						hit.setDeltaMovement(way.x * 1.5, 0.35, way.z * 1.5);
						hit.needsSync = true;
					}
				});
			});
		}

		/** Only when it is dark. A lane goes out and the coat is at the end of it. */
		private Move walkThrough() {
			return Move.of("Walk Through", (fight, target, windup) -> {
				Vec3 from = boss().position();
				Vec3 way = com.civilcraft.slayer.Kit.flat(target.position().subtract(from));
				Vec3 to = from.add(way.scale(26));
				Telegraph mark = Telegraph.line(level(), from, to, 3.0, windup, GREY);
				fight.face(to);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(20), 0.9, from);
					boss().teleportTo(to.x, to.y, to.z);
				});
			});
		}

		/** The coat opens. Everything but the ground right under the hook goes cold and the lamps go with it. */
		private Move overcoat() {
			return Move.of("Overcoat", (fight, target, windup) -> {
				Vec3 at = boss().position();
				Telegraph mark = Telegraph.ring(level(), at, 7.5, 30, windup, GREY);
				Acts.sound(boss(), "block.bell.resonate", 3, 0.5);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(24), 0.6, at);
					Nightlight.snuff(level(), at, 40);
				});
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState doorwood = Blk.of("dark_oak_planks"), panel = Blk.of("spruce_planks"), coat = Blk.of("gray_wool"), collar = Blk.of("blue_wool"), brass = Blk.of("copper_block"),
				dark = Blk.of("black_wool"), strap = Blk.of("red_wool");
			Body door = Body.on(boss())
				.block(doorwood, 0, 3.6, 0.7, 4.2f, 7.4f, 0.4f).block(panel, 0, 5.4, 0.45, 3.0f, 2.2f, 0.15f).block(panel, 0, 2.2, 0.45, 3.0f, 2.8f, 0.15f)
				.block(brass, 1.6, 3.4, 0.4, 0.4f, 0.4f, 0.3f)
				.block(coat, 0, 3.0, 0, 2.6f, 4.6f, 0.9f).block(coat, 0, 5.5, 0, 3.4f, 1.0f, 1.0f).block(collar, 0, 6.2, 0.1, 3.0f, 0.9f, 1.3f)
				.block(coat, -1.9, 3.0, 0, 0.8f, 3.8f, 0.8f).block(coat, 1.9, 3.0, 0, 0.8f, 3.8f, 0.8f).block(strap, 0, 1.0, 0, 2.6f, 0.2f, 0.95f)
				.block(brass, 0, 7.5, 0.3, 0.4f, 1.0f, 0.4f).block(brass, 0.4, 8.0, 0.3, 0.8f, 0.3f, 0.4f)
				.block(dark, 0, 8.5, 0.3, 2.6f, 0.2f, 2.6f).block(dark, 0, 9.0, 0.3, 1.4f, 0.9f, 1.4f);
			door.start();
			onCleanup(door::stop);
		}
	}
}
