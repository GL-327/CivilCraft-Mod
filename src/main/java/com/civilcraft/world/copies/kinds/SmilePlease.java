package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.economy.Coins;
import com.civilcraft.economy.Reason;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.mobs.Loot;
import com.civilcraft.mobs.MobType;
import com.civilcraft.mobs.boss.BossFight;
import com.civilcraft.mobs.boss.Move;
import com.civilcraft.mobs.look.Look;
import com.civilcraft.slayer.Body;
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
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Noise;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ColorParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy F4, Smile Please. Subject: one group, posed, E-4. Photograph not taken. Everything holds still for a photograph that is never
 * taken: hills stand in rows with the small ones at the front, trees lean in to fit the frame, rivers bend to stay in shot and a lens
 * hangs over each patch of land and turns. The one thing only this copy does is to hold still. Whatever a lens faces cannot move while
 * somebody there holds still, and when they move the pose breaks for everything at once.
 */
public final class SmilePlease extends Copy {
	private static final String[] PARTS = {"group_rows", "lean_wood", "bend_water", "held_breath"};
	private static final int PAPER = 0xE8DCC0;
	private static final int WHITE = 0xFFFFFF;
	private static final int SEPIA = 0xA89470;
	/** One lens hangs over each square of land this wide. A full turn of it takes 75 seconds. */
	private static final int CELL = 320;
	private static final double TURN = Math.PI * 2 / 1500;
	private static final double BEAM = 0.5;
	/** Per player: seconds held still, last x, last z, seen by a lens during the hold, seconds in view and still, most held at once. */
	private static final Map<UUID, int[]> POSE = new HashMap<>();
	private static final Map<UUID, Long> THAW = new HashMap<>();
	private static final Map<UUID, Integer> CLICKS = new HashMap<>();
	private static Acts acts;
	private static MobType smiler;
	private static MobType standin;
	private static MobType blur;
	private static MobType body;

	public SmilePlease() {
		super(Letter.F, 4, "Smile Please", 0xD8C9A4);
	}

	@Override
	public String subject() {
		return "one group, posed, E-4. Photograph not taken";
	}

	@Override
	public String subjectPlace() {
		return "smileplease_the_group";
	}

	@Override
	public String thinPointPlace() {
		return "smileplease_the_gap";
	}

	@Override
	public String postPlace() {
		return "smileplease_post";
	}

	@Override
	public String arrival() {
		return "Reading: still. Somebody has just said hold it there.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:smileplease_albumen", "cc:smileplease_mount", "cc:smileplease_backdrop");
	}

	@Override
	public String bossPlace() {
		return "smileplease_risers";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Frame(seed);
	}

	/** Where the lens over this spot is and which way it faces now: x, z and a bearing in radians. */
	private static void lens(ServerLevel level, double x, double z, double[] out) {
		int ix = Math.floorDiv((int) Math.floor(x), CELL), iz = Math.floorDiv((int) Math.floor(z), CELL);
		out[0] = (ix + 0.5) * CELL;
		out[1] = (iz + 0.5) * CELL;
		out[2] = Noise.unit(Noise.hash(level.getSeed() ^ 77, ix, iz)) * Math.PI * 2 + level.getGameTime() * TURN;
	}

	/** True when the lens over a spot is facing it, or the spot is right under the lens. */
	private static boolean framed(ServerLevel level, double x, double z) {
		double[] l = new double[3];
		lens(level, x, z, l);
		double dx = x - l[0], dz = z - l[1];
		if (dx * dx + dz * dz < 900) {
			return true;
		}
		return Math.abs(Math.IEEEremainder(Math.atan2(dz, dx) - l[2], Math.PI * 2)) < BEAM;
	}

	private static int stillFor(ServerPlayer player) {
		int[] pose = POSE.get(player.getUUID());
		return pose == null ? 0 : pose[0];
	}

	private static void freeze(ServerLevel level, LivingEntity each) {
		Acts.effect(each, MobEffects.SLOWNESS, 2, 6);
		if (each instanceof Mob mob) {
			mob.setTarget(null);
			mob.setNoAi(true);
			THAW.put(mob.getUUID(), level.getGameTime() + 25);
			Tasks.later(26, () -> {
				Long until = THAW.get(mob.getUUID());
				if (until != null && until <= mob.level().getGameTime()) {
					THAW.remove(mob.getUUID());
					mob.setNoAi(false);
				}
			});
		}
	}

	private static void flash(ServerLevel level, Vec3 at) {
		level.sendParticles(ColorParticleOption.create(ParticleTypes.FLASH, WHITE), at.x, at.y + 1.5, at.z, 1, 0, 0, 0, 0);
	}

	/**
	 * Holding still. Every second a player who has not moved and is in view of a lens holds the pose: everything hostile within 36
	 * blocks stops where it is and drops its target. Moving after three seconds of that breaks the pose for all of it at once and
	 * everything it held lunges. A pose kept for a full minute is printed and pays for each thing in the picture. Now and then
	 * something small goes wrong and nobody says what.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		int[] pose = POSE.computeIfAbsent(player.getUUID(), key -> new int[6]);
		BlockPos at = player.blockPosition();
		Vec3 here = player.position();
		boolean moved = Math.abs(at.getX() - pose[1]) > 1 || Math.abs(at.getZ() - pose[2]) > 1;
		pose[1] = at.getX();
		pose[2] = at.getZ();
		boolean seen = framed(level, here.x, here.z);
		if (moved) {
			if (pose[4] >= 3) {
				for (LivingEntity each : Gear.nearby(level, here, 40, Gear.enemies(player))) {
					if (each instanceof Mob mob && THAW.remove(mob.getUUID()) != null) {
						mob.setNoAi(false);
						Acts.effect(each, MobEffects.SPEED, 3, 2);
					}
				}
				Acts.sound(player, "block.glass.break", 1.2, 1.4);
				Sfx.burst(level, here.add(0, 1, 0), ParticleTypes.CLOUD, 12, 0.5);
			}
			pose[0] = 0;
			pose[3] = 0;
			pose[4] = 0;
			pose[5] = 0;
		} else {
			pose[0]++;
			if (seen) {
				pose[3] = 1;
				pose[4]++;
				List<LivingEntity> held = new ArrayList<>();
				for (LivingEntity each : Gear.nearby(level, here, 36, Gear.enemies(player))) {
					if (BossFight.of(each) == null) {
						held.add(each);
						freeze(level, each);
					}
				}
				pose[5] = Math.max(pose[5], held.size());
				if (pose[4] == 1) {
					Acts.sound(player, "block.note_block.hat", 1, 0.6);
				}
				if (pose[0] >= 60) {
					int count = Math.min(8, pose[5]);
					pose[0] = 0;
					pose[3] = 0;
					pose[5] = 0;
					if (count > 0) {
						Coins.give(player.getUUID(), Math.round(60 * Math.pow(40, depth())) * count, Reason.TUNNEL_RUN, "A print of " + count);
						Txt.actionBar(player, "&7Printed. " + count + " in the picture.");
						Acts.sound(player, "item.book.page_turn", 1.2, 0.8);
						flash(level, here);
					}
				}
			}
		}
		double[] l = new double[3];
		lens(level, here.x, here.z, l);
		double dirX = Math.cos(l[2]), dirZ = Math.sin(l[2]);
		double along = (here.x - l[0]) * dirX + (here.z - l[1]) * dirZ;
		if (along > 0) {
			for (int i = -2; i <= 2; i++) {
				double s = along + i * 12;
				if (s > 10) {
					Sfx.burst(level, new Vec3(l[0] + dirX * s, here.y + 2.5, l[1] + dirZ * s), ParticleTypes.END_ROD, 2, 0.15);
				}
			}
		}
		int roll = level.getRandom().nextInt(900);
		if (roll == 0) {
			Txt.actionBar(player, "&7Lovely.");
			Acts.sound(level, here.add(0, 3, 0), "block.amethyst_block.chime", 1.4, 0.7);
			Sfx.circle(level, here.add(0, 0.2, 0), 2.5, ParticleTypes.END_ROD, 24);
		} else if (roll == 1) {
			List<LivingEntity> near = Gear.nearby(level, here, 20, Gear.enemies(player));
			if (!near.isEmpty() && near.get(0) instanceof Mob mob && BossFight.of(mob) == null) {
				Component old = mob.getCustomName();
				boolean shown = mob.isCustomNameVisible();
				mob.setCustomName(player.getName());
				mob.setCustomNameVisible(true);
				mob.setTarget(null);
				mob.setNoAi(true);
				Tasks.later(400, () -> {
					mob.setCustomName(old);
					mob.setCustomNameVisible(shown);
					mob.setNoAi(false);
				});
			}
		} else if (roll == 2) {
			flash(level, here);
			Acts.sound(level, here, "entity.breeze.wind_burst", 0.6, 1.8);
			List<LivingEntity> near = Gear.nearby(level, here, 30, Gear.enemies(player));
			if (!near.isEmpty()) {
				Acts.effect(near.get(level.getRandom().nextInt(near.size())), MobEffects.BLINDNESS, 12, 0);
			}
		}
	}

	/**
	 * Four kinds of ground in cells about 230 blocks across. Group rows are risers: hills stand in rows five deep with the small ones
	 * at the front and a trench between each row. The lean wood is a meadow whose trees all lean toward the middle of the cell. Bend
	 * water is a river that swings across its cell to stay in shot. Held breath is ground that has been held too long: stepped, sagging
	 * and pitted.
	 */
	private static final class Frame extends Land {
		private static final int BASE = 80;
		private static final int WATER = 81;
		private final BlockState albumen = b("cc:smileplease_albumen"), gloss = b("cc:smileplease_gloss"), mount = b("cc:smileplease_mount"), back = b("cc:smileplease_backdrop"),
			bed = b("bedrock"), water = b("water"), air = b("air"), gilt = b("gold_block"), glass = b("glass"), frost = b("white_stained_glass"), log = b("birch_log[axis=y]"),
			leaves = b("oak_leaves[persistent=true]"), bench = b("white_concrete"), reed = b("birch_fence"), cloth = b("light_gray_wool"), plank = b("dark_oak_planks"),
			pole = b("stripped_dark_oak_log[axis=y]");

		Frame(long seed) {
			super(seed);
		}

		@Override
		public int seaLevel() {
			return WATER + 1;
		}

		private final class Here {
			int kind;
			int row;
			double h;
			boolean river;

			Here(int x, int z) {
				Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 230);
				kind = (int) (cell.roll(1) * 4);
				double blend = Noise.step(2, 46, cell.edge());
				double own;
				switch (kind) {
					case 0 -> {
						int line = Math.floorDiv(z, 34);
						row = Math.floorMod(line, 5);
						double bump = Math.max(0, 0.5 + 0.5 * Math.cos(Math.PI * 2 * (x + Math.floorMod(line, 2) * 26) / 52.0));
						own = BASE + 3 + (row * 7 + 4) * Math.pow(bump, 1.4);
						if (Math.floorMod(z, 34) < 3) {
							own = BASE - 1;
						}
					}
					case 1 -> own = BASE + 4 + 6 * Noise.layers(seed ^ 3, x, z, 90, 2);
					case 2 -> {
						double mid = 115 + 50 * Math.sin(x * 0.022 + cell.roll(2) * 6.28);
						double off = Math.abs(Math.floorMod(z, 230) - mid);
						if (off < 14) {
							river = true;
							double t = off / 14;
							own = Noise.mix(BASE - 7, BASE + 3, t * t);
						} else {
							own = BASE + 3 + 3 * Noise.at(seed ^ 6, x, z, 30);
						}
					}
					default -> {
						double v = Math.pow(Math.max(0, 0.5 + 0.5 * Noise.layers(seed ^ 8, x, z, 100, 3)), 1.3) * 28;
						own = BASE + 4 + Math.floor(v / 5) * 5 + (Noise.unit(Noise.hash(seed ^ 9, Math.floorDiv(x, 9), Math.floorDiv(z, 9))) < 0.3 ? 1 : 0);
						if (Noise.at(seed ^ 10, x, z, 40) > 0.62) {
							own = BASE - 6 + 2 * Noise.at(seed ^ 11, x, z, 6);
						}
					}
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
			c.fill(c.minY + 1, top, mount);
			for (int y = c.minY + 2; y < top - 3; y++) {
				int s = Math.floorMod(y * 2 + (int) (c.x * 0.15 + c.z * 0.1), 19);
				if (s < 2) {
					c.set(y, gloss);
				} else if (Math.floorMod(y * 3 + c.x, 29) == 0) {
					c.set(y, back);
				}
			}
			switch (h.kind) {
				case 0 -> {
					c.fill(top - 2, top - 1, gloss);
					c.set(top, Math.floorMod(c.z, 34) < 3 ? mount : albumen);
				}
				case 1 -> {
					c.fill(top - 2, top - 1, back);
					c.set(top, albumen);
				}
				case 2 -> {
					c.fill(top - 2, top - 1, gloss);
					c.set(top, h.river ? gloss : albumen);
					if (top < WATER) {
						c.fill(top + 1, WATER, water);
					}
				}
				default -> {
					c.fill(top - 3, top - 1, gloss);
					c.set(top, top < BASE - 2 ? mount : back);
				}
			}
		}

		@Override
		public void dress(Dresser d) {
			// Group rows: gilt frames stand over the risers and low benches sit at the front of each row.
			d.scatter(0.1, 0, (x, y, z) -> d.arch(x, y, z, d.range(0.0, Math.PI), d.range(14.0, 22.0), d.range(14.0, 24.0), 1.1, gilt));
			d.scatter(0.5, 0, (x, y, z) -> d.blob(x, y, z, d.range(2.0, 4.0), 0.9, 1.2, 0.2, false, bench));
			// The lean wood: every tree leans toward the middle of its cell, about as far as it is tall.
			d.scatter(1.2, 1, (x, y, z) -> {
				Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 230);
				double dx = cell.x() - x, dz = cell.z() - z, len = Math.max(1, Math.hypot(dx, dz));
				int height = d.range(9, 16);
				double lx = dx / len * height * 0.5, lz = dz / len * height * 0.5;
				d.beam(x, y - 1, z, x + lx, y + height, z + lz, 1.1, 0.7, log);
				d.blob(x + lx, y + height, z + lz, d.range(3.0, 4.5), 2.6, d.range(3.0, 4.5), 0.35, true, leaves);
			});
			// Bend water: reeds in rows and a pale float or two.
			d.scatter(1.0, 2, (x, y, z) -> d.post(x, y, z, d.range(3, 6), reed));
			d.scatter(0.4, 2, (x, y, z) -> d.blob(x, y, z, 2.5, 1.0, 2.5, 0.3, false, frost));
			// Held breath: poles that gave under their own weight and sheets that sag from them.
			d.scatter(0.4, 3, (x, y, z) -> d.spike(x, y, z, 1.3, d.range(8, 14), d.range(-7.0, 7.0), d.range(-7.0, 7.0), pole));
			d.scatter(0.5, 3, (x, y, z) -> d.blob(x, y + 2, z, d.range(3.0, 6.0), 1.4, d.range(3.0, 6.0), 0.4, false, cloth));
			d.scatter(0.3, 3, (x, y, z) -> d.hang(x, y + 9, z, d.range(4, 9), plank));
			// A lens over the middle of its cell: a ring of gilt round a disc of glass, hung from a cable that goes up into the sky.
			int ix = Math.floorDiv(d.x0 + 8, CELL), iz = Math.floorDiv(d.z0 + 8, CELL);
			int cx = (int) ((ix + 0.5) * CELL), cz = (int) ((iz + 0.5) * CELL);
			if (cx >= d.x0 && cx <= d.x0 + 15 && cz >= d.z0 && cz <= d.z0 + 15) {
				for (int step = 0; step < 72; step++) {
					double a = Math.PI * 2 * step / 72;
					for (int y = 190; y <= 192; y++) {
						d.set(cx + (int) Math.round(Math.cos(a) * 9), y, cz + (int) Math.round(Math.sin(a) * 9), gilt);
						d.set(cx + (int) Math.round(Math.cos(a) * 8), y, cz + (int) Math.round(Math.sin(a) * 8), gilt);
					}
				}
				d.disc(cx, 191, cz, 7, false, glass);
				d.beam(cx, 193, cz, cx, 255, cz, 1.5, 1.5, gilt);
			}
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("smileplease_albumen", "Albumen", 1.0, 0, "Paper coated in egg white and stood in the light. It is cream and a little too smooth to walk on.");
		kit.block("smileplease_gloss", "Gloss", 0.9, 0, "Print paper with the shine left on. It holds your reflection a moment after you pass.");
		kit.block("smileplease_mount", "Mount Card", 1.3, 0, "The stiff grey card a photograph is stuck to. It does not bend. It has been told not to.");
		kit.block("smileplease_backdrop", "Backdrop", 0.7, 0, "A painted cloth, hung behind people so they look as though they are somewhere.");
		kit.ore("smileplease_shutterbrass", "Shutterbrass", 0, -20, 140, 0, Items.RAW_COPPER, "Brass cut into leaves that overlap. They open and close on the edge of a second.");
		kit.ore("smileplease_smilestone", "Smilestone", 1, -40, 120, 0, Items.QUARTZ, "Pale stone with a curve in every piece. Break it and each half is smiling.");
		kit.ore("smileplease_posegold", "Posegold", 2, -64, 40, 3, Items.GOLD_NUGGET, "Gold that was told to keep its arms down. It is warm and quite stiff.");
		kit.ore("smileplease_squintite", "Squintite", 3, -64, 0, 1, Items.AMETHYST_SHARD, "A crystal that is mostly a narrowed eye. It lights when you are not looking straight at it.");
		kit.part("smileplease_blurred_print", "Blurred Print", Items.PAPER, "The back row of a group, out of focus. They are all taller than the people in front.");

		kit.armour("smileplease_sunday", "Sunday Best", new String[] {"Frame Collar", "Square Shoulders", "Pressed Trousers", "Polished Shoes"}, 0xC9A24A, 1.0,
				"Best clothes gone stiff. A fixed smile looks out of a picture frame that sits round the head and shoulders.", HEALTH, 40, DEFENSE, 20)
			.two("Pressed. +40 Defense and +20 Health.", DEFENSE, 40, HEALTH, 20)
			.four("Hold the Pose: every three seconds you stand still is 30 more Defense, to 180. With the whole set worn a hit after twelve quiet seconds is a flash. Everything within five blocks is held for two seconds and cut for 150.", STRENGTH, 40)
			.always(player -> {
				int still = stillFor(player);
				if (still >= 3 && acts != null) {
					acts.buff(player, "smileplease_pose", 3.5, DEFENSE, 30 * Math.min(6, still / 3));
				}
			})
			.on(1, Kit.onHurt("Say Cheese", 12, "With the whole set worn, a hit after twelve quiet seconds flashes. Everything within five blocks is held for two seconds and cut for 150.", (player, attacker) -> {
				if (Gear.setForm(player, "smileplease_sunday") <= 0) {
					return;
				}
				ServerLevel level = player.level();
				Vec3 at = player.position();
				Gear.nearby(level, at, 5, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 150);
					if (!Gear.resistsControl(each)) {
						Acts.effect(each, MobEffects.SLOWNESS, 2, 6);
					}
				});
				flash(level, at);
				Acts.sound(player, "block.respawn_anchor.charge", 1.2, 1.6);
			})).make();

		kit.gear("smileplease_cane", "Posing Cane", ItemKind.SWORD, true, "A swordstick for moving people about. It has always put them exactly where it wanted them.",
			List.of(Kit.click("Hold It", 60, 9, "A cone eight blocks long ahead of you is held. Everything in it is cut for 260 and cannot move for three seconds.", player -> {
				Vec3 at = player.position(), look = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				Gear.nearby(player.level(), at, 8, Gear.enemies(player)).stream().filter(each -> each.position().subtract(at).normalize().dot(look) > 0.5).forEach(each -> {
					act.strike(player, each, 260);
					if (!Gear.resistsControl(each)) {
						Acts.effect(each, MobEffects.SLOWNESS, 3, 6);
					}
				});
				Sfx.burst(player.level(), at.add(look.scale(4)).add(0, 1, 0), ParticleTypes.END_ROD, 20, 1.4);
				Acts.sound(player, "block.note_block.bell", 1.2, 0.7);
			})), DAMAGE, 200, STRENGTH, 85, CRIT_DAMAGE, 50, SPEED, 6);
		kit.gear("smileplease_shutter_knife", "Shutter Knife", ItemKind.DAGGER, false, "Six thin leaves that close on whatever is in them. They are quick and quite exact.",
			List.of(Kit.onHit("Click", 0, "Every third hit clicks. The target cannot move for a second and a half and everything within three blocks of it is cut for 220.", (player, target) -> {
				int n = CLICKS.merge(player.getUUID(), 1, Integer::sum);
				if (n >= 3) {
					CLICKS.put(player.getUUID(), 0);
					Acts.effect(target, MobEffects.SLOWNESS, 1.5, 6);
					Gear.nearby(player.level(), target.position(), 3, Gear.enemies(player)).forEach(each -> act.strike(player, each, 220));
					Acts.sound(player, "block.lever.click", 1.2, 1.8);
				}
			})), DAMAGE, 148, STRENGTH, 70, CRIT_CHANCE, 22, CRIT_DAMAGE, 55, SPEED, 14);
		kit.gear("smileplease_tripod", "Tripod", ItemKind.SPEAR, false, "Three legs and a barrel. It has stood in the same three holes for so long that it has made them.",
			List.of(Kit.click("Set Up", 50, 10, "Plants itself where you look, up to fourteen blocks away. For six seconds everything within five blocks is slowed and cut for 80 twice a second.", player -> {
				Vec3 at = Acts.aim(player, 14);
				Acts.patch(player, at, 0xE8DCC0, 5, 120, each -> {
					act.strike(player, each, 80);
					Acts.effect(each, MobEffects.SLOWNESS, 1, 3);
				});
				Sfx.circle(player.level(), at.add(0, 0.4, 0), 5, ParticleTypes.END_ROD, 30);
				Acts.sound(player, "block.chain.place", 1.2, 0.8);
			})), DAMAGE, 180, STRENGTH, 90, SPEED, 8);
		kit.gear("smileplease_crop_axe", "Cropping Axe", ItemKind.AXE, false, "It takes a rectangle out of the world and leaves the rest where it is.",
			List.of(Kit.click("Crop", 55, 8, "A box twelve blocks long and seven wide is cut out in front of you. Everything inside it is cut for 250 and thrown up.", player -> {
				Vec3 at = player.position(), look = com.civilcraft.slayer.Kit.flat(player.getLookAngle()), side = new Vec3(-look.z, 0, look.x);
				Gear.nearby(player.level(), at.add(look.scale(6)), 8, Gear.enemies(player)).forEach(each -> {
					Vec3 rel = each.position().subtract(at);
					double f = rel.dot(look), s = rel.dot(side);
					if (f >= 1 && f <= 12 && Math.abs(s) <= 3.5) {
						act.strike(player, each, 250);
						if (!Gear.resistsControl(each)) {
							each.setDeltaMovement(0, 0.6, 0);
							each.needsSync = true;
						}
					}
				});
				for (int i = 1; i <= 12; i += 2) {
					Sfx.burst(player.level(), at.add(look.scale(i)).add(side.scale(3.5)).add(0, 1, 0), ParticleTypes.CRIT, 3, 0.1);
					Sfx.burst(player.level(), at.add(look.scale(i)).add(side.scale(-3.5)).add(0, 1, 0), ParticleTypes.CRIT, 3, 0.1);
				}
				Acts.sound(player, "item.axe.strip", 1.2, 0.7);
			})), DAMAGE, 212, STRENGTH, 95, DEFENSE, 12);
		kit.gear("smileplease_light_meter", "Light Meter", ItemKind.STAFF, false, "A needle that swings when anything moves. Nothing here has told it not to.",
			List.of(Kit.click("Exposure", 70, 12, "A patch of light lies where you look for five seconds, six blocks wide. Whatever in it moves is cut for 150 each time it does. What stands still is left alone.", player -> {
				Vec3 at = Acts.aim(player, 16);
				Map<UUID, Vec3> seen = new HashMap<>();
				Acts.patch(player, at, 0xFFFFFF, 6, 100, each -> {
					Vec3 before = seen.put(each.getUUID(), each.position());
					if (before != null && before.distanceToSqr(each.position()) > 0.04) {
						act.strike(player, each, 150);
					}
				});
				Sfx.circle(player.level(), at.add(0, 0.5, 0), 6, ParticleTypes.CLOUD, 30);
				Acts.sound(player, "block.beacon.activate", 1, 1.8);
			})), DAMAGE, 82, INTELLIGENCE, 230);

		kit.tool(ItemKind.PICKAXE, "smileplease_flash_pick", "Flash Pick", "A miner's pick with a bulb on the end. It lights the face and not the work.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "smileplease_trimmer", "Print Trimmer", "A guillotine on a handle. It makes everything the same size as the paper.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "smileplease_bucket_spade", "Tray Spade", "Made for lifting a print out of the bath. It does the same to ground.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "smileplease_dust_hoe", "Dust Hoe", "A long scythe for lifting the dust that settles on a group left standing.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "smileplease_cable_rod", "Cable Rod", "A shutter cable and a float. It is a long way to the other end.", null, INTELLIGENCE, 20);

		kit.charm("smileplease_name_card", "Name Card", Items.PAPER, "Front row, left to right. Somebody has crossed out the one on the end.",
			"While you have not moved for five seconds you mend 2% of your health every five seconds.", player -> {
				if (stillFor(player) >= 5 && Acts.every(player, "smileplease_name_card", 5)) {
					Acts.heal(player, 0.02);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("smileplease_good_side", "Good Side", Items.GLASS_PANE, "A hand mirror that only shows one profile. It is the one you were told to give.",
			"While you sneak you have 90 more Defense and 25 more Speed.", player -> {
				if (player.isShiftKeyDown()) {
					act.buff(player, "smileplease_good_side", 1, DEFENSE, 90, SPEED, 25);
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("smileplease_picnic_roll", "Picnic Roll", Items.BREAD, "Packed for the group shot and eaten after, when nobody else was left to eat it.", "Eat",
			"Heals 35% of your health and gives 40 more Defense for 20 seconds.", 25, player -> {
				Acts.heal(player, 0.35);
				act.buff(player, "smileplease_picnic_roll", 20, DEFENSE, 40);
			}, "minecraft:bread", 1, "minecraft:sugar", 1);
		kit.food("smileplease_pink_lemonade", "Pink Lemonade", Items.HONEY_BOTTLE, "Poured for the family, in glasses that were all held at the same height.", "Drink",
			"Heals 10% of your health and gives 60 more Intelligence and 20 more Speed for 30 seconds.", 40, player -> {
				Acts.heal(player, 0.1);
				act.buff(player, "smileplease_pink_lemonade", 30, INTELLIGENCE, 60, SPEED, 20);
			}, "minecraft:glass_bottle", 1, "minecraft:sugar", 1);
		kit.odd("smileplease_self_timer", "Self Timer", Items.CLOCK, "Ten seconds and a red light. Whoever set it ran for their place and has not stopped.",
			Kit.click("Run For It", 50, 30, "Sets the timer. After five seconds it flashes. Everything within nine blocks is cut for 300, cannot see for three seconds and cannot move for two.", player -> {
				ServerLevel level = player.level();
				Vec3 at = player.position();
				Acts.sound(player, "block.note_block.hat", 1.2, 1.0);
				for (int i = 1; i <= 4; i++) {
					double pitch = 1.0 + 0.2 * i;
					Tasks.later(i * 20, () -> Acts.sound(level, at, "block.note_block.hat", 1.0, pitch));
				}
				Tasks.later(100, () -> {
					if (!player.isAlive()) {
						return;
					}
					Gear.nearby(level, at, 9, Gear.enemies(player)).forEach(each -> {
						act.strike(player, each, 300);
						if (!Gear.resistsControl(each)) {
							Acts.effect(each, MobEffects.BLINDNESS, 3, 0);
							Acts.effect(each, MobEffects.SLOWNESS, 2, 6);
						}
					});
					flash(level, at);
					Acts.sound(level, at, "entity.generic.explode", 1.0, 1.8);
				});
			}));

		creatures(kit);
		site("smileplease_studio", "The Studio", 4, "smileplease_smiler", "smileplease_smiler", "smileplease_standin");
		site("smileplease_album", "The Album", 3, "smileplease_standin", "smileplease_blur", "smileplease_smiler");
		site("smileplease_chairs", "The Waiting Chairs", 3, "smileplease_blur", "smileplease_smiler", "smileplease_standin");
		// Subject site, thin point and post: written as structures, hooks to come. smileplease_the_group, smileplease_the_gap, smileplease_post.
		kit.loot("smileplease_studio", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("smileplease_picnic_roll", 1, 3, 0.6), Loot.rare("smileplease_name_card", 0.02));
		kit.loot("smileplease_album", Loot.drop("minecraft:glass_bottle", 2, 6, 0.7), Loot.drop("smileplease_pink_lemonade", 1, 2, 0.5), Loot.rare("smileplease_good_side", 0.02));
		kit.loot("smileplease_chairs", Loot.drop("minecraft:sugar", 3, 8, 0.7), Loot.drop("smileplease_picnic_roll", 1, 3, 0.6));
		kit.loot("smileplease_risers", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("smileplease_pink_lemonade", 2, 4, 0.8));
		kit.loot("smileplease_the_group", Loot.drop("smileplease_self_timer", 1, 1, 1.0), Loot.drop("smileplease_picnic_roll", 2, 4, 0.8));
		kit.loot("smileplease_the_gap", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("smileplease_pink_lemonade", 1, 2, 0.6));
		kit.loot("smileplease_post", Loot.drop("smileplease_picnic_roll", 2, 4, 0.8), Loot.drop("smileplease_pink_lemonade", 1, 3, 0.7));
	}

	private void creatures(Kit kit) {
		smiler = kit.creature(MobType.define("smileplease_smiler", EntityTypes.ZOMBIE).name("Smiler").hp(22).speed(0.9).every(60, mob -> {
			// It plants itself and a bar of white is laid between you and it. Step off the bar before it closes.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 196 && player.distanceToSqr(mob) > 9) {
				Vec3 from = mob.position(), to = player.position();
				mob.setDeltaMovement(0, 0, 0);
				Telegraph bar = Telegraph.line((ServerLevel) mob.level(), from, to, 2.2, 28, WHITE);
				bar.onFire(() -> {
					if (player.isAlive() && bar.contains(player.position())) {
						Damage.deal(player, mob, Hit.mob(com.civilcraft.stats.Vitals.maxHp(player) * 0.07).knockback(0));
					}
				});
				Acts.sound(mob, "block.lever.click", 1.2, 1.6);
			}
		}), Look.suit("smileplease_smiler").withHead());
		standin = kit.creature(MobType.define("smileplease_standin", EntityTypes.ZOMBIE).name("Stand-In").hp(26).speed(0.8).every(80, mob -> {
			// It takes a pose and nothing gets through it for three seconds. Wait it out or hit it from behind.
			if (mob.getTarget() != null) {
				mob.setDeltaMovement(0, 0, 0);
				Acts.effect(mob, MobEffects.RESISTANCE, 3, 3);
				Sfx.burst((ServerLevel) mob.level(), mob.position().add(0, 1, 0), ParticleTypes.END_ROD, 6, 0.2);
			}
		}), Look.suit("smileplease_standin").withHead());
		blur = kit.creature(MobType.define("smileplease_blur", EntityTypes.ZOMBIE).name("Blur").hp(20).speed(1.25).every(70, mob -> {
			// Out of focus: it goes unseen for a moment and is a few steps nearer when it comes back.
			if (mob.getTarget() != null && mob.distanceToSqr(mob.getTarget()) > 25) {
				Vec3 toward = mob.getTarget().position().subtract(mob.position()).normalize().scale(4);
				Acts.effect(mob, MobEffects.INVISIBILITY, 1.5, 0);
				mob.teleportTo(mob.getX() + toward.x, mob.getY(), mob.getZ() + toward.z);
				Sfx.burst((ServerLevel) mob.level(), mob.position().add(0, 1, 0), ParticleTypes.CLOUD, 8, 0.2);
			}
		}), Look.suit("smileplease_blur").withHead());
		MobType photographer = kit.creature(MobType.define("smileplease_photographer", EntityTypes.VINDICATOR).name("Photographer").hp(48).speed(1.0).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:spyglass").every(50, mob -> {
				// It counts you in. A ring of light settles on you and goes off. Walk out of it.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 36 && player.distanceToSqr(mob) < 400) {
					Vec3 at = player.position();
					Telegraph.circle((ServerLevel) mob.level(), at, 3, 40, WHITE).onFire(() -> {
						if (player.isAlive() && player.position().distanceTo(at) <= 3) {
							Damage.deal(player, mob, Hit.mob(com.civilcraft.stats.Vitals.maxHp(player) * 0.09).knockback(0));
							Acts.effect(player, MobEffects.BLINDNESS, 1.5, 0);
						}
					});
					Acts.sound(mob, "block.note_block.hat", 1.2, 0.8);
				}
			}), Look.suit("smileplease_photographer").withHead());
		local(smiler, 6);
		local(standin, 4);
		local(blur, 3);
		hunter(photographer);
		body = kit.creature(CopyBoss.body("smileplease_back_row", "The Back Row", EntityTypes.ZOMBIE, 3.2), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new TheBackRow(this, level, centre, participants);
	}

	/**
	 * The Back Row: tall figures who stand behind every group with their faces just out of focus. A lens sweeps the arena. They hold
	 * still and take more from every hit while it is on them, and every moment it is off them they come closer. Crouch and the lens
	 * turns toward them, but it cannot be kept on them for long.
	 */
	private static final class TheBackRow extends CopyBoss {
		private double lens = 0;
		private int lock;
		private int onRowFor;
		private int tired;
		private int closer;
		private boolean onRow;
		private Move stepMove;

		TheBackRow(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("smileplease_good_side", 0.06), rare("smileplease_name_card", 0.06));
			basicAttack(pct(9), 1.7);
			stepMove = stepCloser();
			move(stepMove, 1.6, 11);
			move(holdIt(), 2.0, 13);
			move(circles("Rows", PAPER, 3.2, 12, null, target -> round(boss().position(), 6, 9, boss().getRandom().nextDouble() * 6)), 1.4, 9);
			move(lanes("Group Shot", WHITE, 2.4, 14, target -> List.of(boss().position(), target.position().add(target.position().subtract(boss().position()).normalize().scale(10)))), 1.4, 8);
			move(lovely().fromPhase(2), 2.0, 20);
			phase(0.6, () -> {
				say("&7Somebody at the back leans in to be seen.");
				call(smiler, 2, 9);
			});
			phase(0.3, () -> {
				say("&7The faces at the back come into focus a little.");
				call(blur, 2, 9);
			});
		}

		private static double wrap(double angle) {
			return Math.IEEEremainder(angle, Math.PI * 2);
		}

		private boolean inBeam(Vec3 at) {
			Vec3 c = centre();
			double dx = at.x - c.x, dz = at.z - c.z;
			return dx * dx + dz * dz < 9 || Math.abs(wrap(Math.atan2(dz, dx) - lens)) < BEAM;
		}

		@Override
		protected double damageTakenScale() {
			return onRow ? 1.5 : 1.0;
		}

		@Override
		protected void tickBody() {
			super.tickBody();
			Vec3 c = centre(), b = boss().position();
			double row = Math.atan2(b.z - c.z, b.x - c.x), off = wrap(row - lens);
			boolean crouching = tired <= 0 && present().stream().anyMatch(ServerPlayer::isShiftKeyDown);
			if (tired > 0) {
				tired--;
			}
			if (lock > 0) {
				lock--;
			} else if (crouching) {
				lens += Math.signum(off) * Math.min(Math.abs(off), 0.05);
			} else {
				lens += 0.006;
			}
			onRow = Math.abs(wrap(row - lens)) < 0.3 && Math.hypot(b.x - c.x, b.z - c.z) > 3;
			if (onRow) {
				boss().setDeltaMovement(0, Math.min(0, boss().getDeltaMovement().y), 0);
				boss().getNavigation().stop();
				if (!stunned()) {
					stun(4);
				}
				if (crouching && ++onRowFor > 120) {
					onRowFor = 0;
					tired = 200;
					say("&7Somebody in the row blinks.");
					castNext(stepMove);
				}
			} else {
				onRowFor = 0;
			}
			if (boss().tickCount % 4 == 0) {
				for (int r = 4; r <= 32; r += 4) {
					Sfx.burst(level(), new Vec3(c.x + Math.cos(lens) * r, c.y + 1.2, c.z + Math.sin(lens) * r), ParticleTypes.END_ROD, 1, 0.1);
				}
			}
		}

		/** It takes a step toward the nearest person and a circle marks where it lands. Each step it takes makes the next one hit harder. */
		private Move stepCloser() {
			return Move.of("Step Closer", (fight, target, windup) -> {
				Vec3 from = boss().position(), to = target.position();
				Vec3 way = com.civilcraft.slayer.Kit.flat(to.subtract(from));
				double len = Math.max(0, Math.min(8, from.distanceTo(to) - 2));
				Vec3 land = from.add(way.scale(len));
				Telegraph mark = Telegraph.circle(level(), land, 3.5 + Math.min(closer, 6) * 0.3, windup, PAPER);
				fight.mark(mark, () -> {
					boss().teleportTo(land.x, land.y, land.z);
					fight.hit(mark, pct(14 + Math.min(closer, 6) * 2), 0.8, land);
					closer++;
					Acts.sound(boss(), "block.anvil.land", 2, 0.6);
				});
			});
		}

		/** Everybody is marked where they stand and has to stay in the mark until it goes off. Anyone who has moved is cut. */
		private Move holdIt() {
			return Move.of("Hold It", (fight, target, windup) -> {
				for (ServerPlayer who : present()) {
					Vec3 at = who.position();
					Telegraph mark = Telegraph.circle(level(), at, 3.0, windup, WHITE);
					fight.mark(mark, () -> {
						if (who.isAlive() && who.position().distanceTo(at) > 1.5) {
							Damage.deal(who, boss(), Hit.mob(pct(20)).knockback(0));
						}
						flash(level(), at);
					});
				}
				Acts.sound(boss(), "block.note_block.hat", 2, 0.6);
			});
		}

		/** The lens stops where it is. A white lane lies along it. Anybody outside the lane when the flash goes is cut and cannot see. */
		private Move lovely() {
			return Move.of("Lovely", (fight, target, windup) -> {
				lock = windup + 4;
				Vec3 c = centre();
				Vec3 end = c.add(Math.cos(lens) * 32, 0, Math.sin(lens) * 32);
				Telegraph lane = Telegraph.line(level(), c, end, 12, windup, WHITE);
				Telegraph all = Telegraph.ring(level(), c, 12, 32, windup, SEPIA);
				Acts.sound(boss(), "block.beacon.power_select", 3, 1.6);
				fight.mark(all, () -> {
					for (ServerPlayer who : present()) {
						if (who.isAlive() && !inBeam(who.position())) {
							Damage.deal(who, boss(), Hit.mob(pct(26)).knockback(0));
							Acts.effect(who, MobEffects.BLINDNESS, 2, 0);
						}
					}
					flash(level(), c);
					Acts.sound(boss(), "entity.generic.explode", 3, 1.8);
					lane.cancel();
				});
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState suitA = Blk.of("gray_concrete"), suitB = Blk.of("light_gray_concrete"), legs = Blk.of("black_concrete"), head = Blk.of("white_stained_glass"), smile = Blk.of("black_concrete");
			Body row = Body.on(boss());
			for (int i = 0; i < 5; i++) {
				double x = -4 + i * 2, z = (i % 2) * 0.4;
				BlockState suit = i % 2 == 0 ? suitA : suitB;
				row.block(legs, x, 1.0, z, 0.8f, 2.0f, 0.6f).block(suit, x, 3.3, z, 1.0f, 2.6f, 0.7f)
					.block(head, x, 5.1, z, 1.0f, 1.0f, 1.0f).block(smile, x, 4.9, z + 0.52, 0.5f, 0.1f, 0.05f);
			}
			row.start();
			onCleanup(row::stop);
		}
	}
}
