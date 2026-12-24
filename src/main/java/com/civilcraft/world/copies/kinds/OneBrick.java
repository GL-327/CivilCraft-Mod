package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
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
import com.civilcraft.vfx.Beam;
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
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy A7, One Brick. Made from the brick that held a stairwell door open in a wrecked lab. Hills that are single bricks as big as
 * villages, laid in running bond with canyons of soft mortar between. Fields of chimneys and the outlines of houses nobody built.
 * Flats of mortar drawn out in trowel lines. Clouds of brick, in courses. The mortar is not set: boots leave prints in it.
 *
 * <p>Subject site: onebrick_subject. Thin point site: onebrick_thin_point. Post: onebrick_post.
 */
public final class OneBrick extends Copy {
	private static final String[] PARTS = {"brick_hills", "chimney_fields", "mortar_flats", "cloud_country"};
	private static final int BRICK = 0xC8553D;
	private static final int LIME = 0xF2EEDC;
	private static final int DEEP = 0x5A2A22;
	private static final Map<UUID, double[]> STILL = new HashMap<>();
	private static final Map<UUID, long[]> COURSES = new HashMap<>();
	private static final Map<UUID, Long> HOOTED = new HashMap<>();
	private static final Map<LivingEntity, Long> CHALKED = new HashMap<>();
	private static BlockState wet;
	private static BlockState trodden;
	private static MobType hodman;
	private static MobType sweep;
	private static MobType gaffer;

	public OneBrick() {
		super(Letter.A, 7, "One Brick", 0xC8553D);
	}

	@Override
	public String subject() {
		return "one brick, propping a fire door open";
	}

	@Override
	public String subjectPlace() {
		return "onebrick_subject";
	}

	@Override
	public String thinPointPlace() {
		return "onebrick_thin_point";
	}

	@Override
	public String postPlace() {
		return "onebrick_post";
	}

	@Override
	public String arrival() {
		return "Reading: low. Somebody is laying bricks nearby and keeps stopping to check.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:laid_brick", "cc:wet_mortar", "cc:soot_brick");
	}

	@Override
	public String bossPlace() {
		return "onebrick_top_course";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Wall(seed);
	}

	/**
	 * The mortar has not set. Boots sink into it a little, slow, and leave a print that stays. Now and then something is laid or
	 * counted a little way off and nobody is there.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		if (wet == null) {
			wet = Blk.of("cc:wet_mortar");
			trodden = Blk.of("cc:trodden_mortar");
		}
		BlockPos under = player.blockPosition().below();
		BlockState below = level.getBlockState(under);
		if (player.onGround() && (below.is(wet.getBlock()) || below.is(trodden.getBlock()))) {
			if (below.is(wet.getBlock())) {
				level.setBlock(under, trodden, 3);
				Acts.sound(player, "block.gravel.step", 0.7, 0.6);
			}
			Acts.effect(player, MobEffects.SLOWNESS, 2, 0);
		}
		var random = level.getRandom();
		Vec3 back = com.civilcraft.slayer.Kit.flat(player.getLookAngle()).scale(-1);
		if (random.nextInt(140) == 0) {
			Acts.sound(level, player.position().add(back.scale(7)), "entity.villager.work_mason", 0.9, 0.8);
		}
		if (random.nextInt(300) == 0) {
			Vec3 ahead = player.position().subtract(back.scale(9));
			Sfx.burst(level, ahead, ParticleTypes.CLOUD, 6, 0.1);
			Acts.sound(level, ahead, "block.stone.place", 1.0, 0.6);
		}
		long shift = level.getGameTime() / 9000;
		Long last = HOOTED.put(player.getUUID(), shift);
		if (last != null && last != shift) {
			Acts.sound(level, player.position().add(back.scale(14)).add(0, 20, 0), "item.goat_horn.sound.0", 2.0, 0.5);
		}
	}

	/**
	 * Four kinds of ground in cells about 230 blocks across. Hills are bricks 120 long and 64 wide laid in running bond with a joint
	 * between, each with its own height and a dome to it. Fields are flat and carry the footings of houses on a loose grid, each with
	 * a chimney. Flats are mortar drawn out in lines. Country is toppled courses under a sky of brick.
	 */
	private static final class Wall extends Land {
		private static final int BASE = 84;
		private static final int ROW = 64;
		private static final int LONG = 120;
		private static final int CELL = 36;
		private final BlockState brick = b("cc:laid_brick"), mortar = b("cc:wet_mortar"), soot = b("cc:soot_brick"), bed = b("bedrock"), air = b("air"), line = b("light_gray_terracotta"),
			furnace = b("furnace[facing=east,lit=true]"), fire = b("campfire[lit=true,signal_fire=true]"), fence = b("dark_oak_fence"), deck = b("dark_oak_planks");

		Wall(long seed) {
			super(seed);
		}

		@Override
		public int seaLevel() {
			return 60;
		}

		/** Everything one column needs to know about the ground there. */
		private final class Here {
			int kind;
			double h;
			boolean joint;

			Here(int x, int z) {
				Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 230);
				kind = (int) (cell.roll(1) * 4);
				double blend = Noise.step(2, 46, cell.edge());
				double base = BASE + 2 * Noise.layers(seed ^ 2, x, z, 300, 3);
				double own;
				switch (kind) {
					case 0 -> {
						int row = Math.floorDiv(z, ROW), xo = x + (row & 1) * (LONG / 2), col = Math.floorDiv(xo, LONG);
						int fx = Math.floorMod(xo, LONG), fz = Math.floorMod(z, ROW);
						double edge = Math.min(Math.min(fx, LONG - 1 - fx), Math.min(fz, ROW - 1 - fz));
						double dome = Noise.step(3, 30, edge);
						double rise = 10 + 34 * Noise.unit(Noise.hash(seed ^ 77, col, row));
						own = BASE + (rise + 2 * Noise.layers(seed ^ 3, x, z, 40, 2)) * dome;
						joint = dome < 0.1 && blend > 0.5;
					}
					case 1 -> own = base + 1.5 * Noise.layers(seed ^ 4, x, z, 60, 2);
					case 2 -> {
						double u = x * 0.92 + z * 0.39;
						own = base - 4 + 1.6 * Math.sin(u / 3.2 + 2.5 * Noise.at(seed ^ 5, x, z, 70)) + 3 * Noise.layers(seed ^ 6, x, z, 110, 2);
					}
					default -> own = base + 6 + 20 * Math.pow(0.5 + 0.5 * Noise.layers(seed ^ 7, x, z, 110, 3), 1.5) + 16 * Math.pow(Noise.ridge(seed ^ 8, x, z, 70), 1.6);
				}
				h = Noise.mix(base, own, blend);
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
			for (int y = c.minY + 1; y <= top; y++) {
				c.set(y, Math.floorMod(y, 4) == 3 ? mortar : y < 4 ? soot : brick);
			}
			// Flues: tunnels where two slow fields cross zero, and deep down the chambers a kiln would have.
			for (int y = -52; y < top - 8; y += 4) {
				double a = Noise.at(seed ^ 31, c.x, y, c.z, 38), q = Noise.at(seed ^ 32, c.x, y, c.z, 38);
				if (Math.abs(a) < 0.06 && Math.abs(q) < 0.06 || y < 12 && Noise.at(seed ^ 34, c.x, y, c.z, 60) > 0.52) {
					c.fill(y, y + 3, air);
				}
			}
			boolean courseLine = Math.floorMod(top, 3) == 0;
			switch (h.kind) {
				case 0 -> {
					if (h.joint) {
						c.fill(top - 2, top, mortar);
					} else {
						c.set(top, courseLine ? line : brick);
					}
				}
				case 1 -> c.set(top, Math.floorMod((c.x >> 2) + (c.z >> 1), 2) == 0 ? brick : line);
				case 2 -> c.fill(top - 2, top, mortar);
				default -> c.set(top, Noise.at(seed ^ 9, c.x, c.z, 45) > 0.45 ? mortar : courseLine ? line : brick);
			}
		}

		/** A square stack that steps in once, hollow, with a ring of fresh brick at the top and a fire at the bottom of the flue. */
		private void stack(Dresser d, int x, int y, int z, int h) {
			int step = (int) (h * 0.6);
			for (int dy = 0; dy <= h + 1; dy++) {
				int half = dy <= step ? 2 : 1;
				for (int dx = -half; dx <= half; dx++) {
					for (int dz = -half; dz <= half; dz++) {
						boolean rim = Math.abs(dx) == half || Math.abs(dz) == half;
						if (rim || dy == step && (dx != 0 || dz != 0)) {
							d.set(x + dx, y + dy, z + dz, dy >= h - 1 || Math.floorMod(dy, 6) == 5 ? brick : soot);
						}
					}
				}
			}
			d.set(x, y + h - 5, z, soot);
			d.set(x, y + h - 4, z, fire);
		}

		/** The footing of a house that was never built: a line of soot brick in the ground, a few courses standing, a door and a hearth. */
		private void house(Dresser d, int gx, int gz) {
			int cx = gx * CELL + 9 + (int) (18 * Noise.unit(Noise.hash(seed ^ 91, gx, gz))), cz = gz * CELL + 9 + (int) (18 * Noise.unit(Noise.hash(seed ^ 92, gx, gz)));
			if (biome(cx, cz) != 1 || Noise.unit(Noise.hash(seed ^ 93, gx, gz)) > 0.8) {
				return;
			}
			int hx = 5 + (int) (3 * Noise.unit(Noise.hash(seed ^ 94, gx, gz))), hz = 4 + (int) (3 * Noise.unit(Noise.hash(seed ^ 95, gx, gz)));
			if (d.close(cx, cz, Math.max(hx, hz) + 4)) {
				return;
			}
			for (int x = cx - hx; x <= cx + hx; x++) {
				for (int z = cz - hz; z <= cz + hz; z++) {
					if ((Math.abs(x - cx) != hx && Math.abs(z - cz) != hz) || !d.reaches(x, z)) {
						continue;
					}
					int g = surface(x, z);
					d.set(x, g, z, soot);
					int courses = z == cz + hz && Math.abs(x - cx) <= 1 ? 0 : (int) (3 * Noise.unit(Noise.hash(seed ^ 96, x, z)));
					for (int k = 1; k <= courses; k++) {
						d.set(x, g + k, z, brick);
					}
				}
			}
			int sx = cx - hx;
			if (d.reaches(sx, cz)) {
				stack(d, sx, surface(sx, cz) + 1, cz, 30 + (int) (45 * Noise.unit(Noise.hash(seed ^ 97, gx, gz))));
				d.set(sx + 3, surface(sx + 3, cz) + 1, cz, furnace);
			}
		}

		/** A heap of bricks cross laid, each course at right angles to the last. */
		private void pallet(Dresser d, int x, int y, int z) {
			int layers = d.range(3, 5);
			for (int i = 0; i < layers; i++) {
				int w = i % 2 == 0 ? 3 : 1, l = i % 2 == 0 ? 1 : 3;
				for (int dx = -w; dx <= w; dx++) {
					for (int dz = -l; dz <= l; dz++) {
						d.set(x + dx, y + i, z + dz, brick);
					}
				}
			}
		}

		private void scaffold(Dresser d, int x, int y, int z, int h) {
			for (int dx = -2; dx <= 2; dx += 4) {
				for (int dz = -2; dz <= 2; dz += 4) {
					d.post(x + dx, y, z + dz, h, fence);
				}
			}
			for (int level = 4; level <= h; level += 4) {
				for (int dx = -2; dx <= 2; dx++) {
					for (int dz = -2; dz <= 2; dz++) {
						if (dx != 0 || dz != 0) {
							d.set(x + dx, y + level - 1, z + dz, deck);
						}
					}
				}
			}
		}

		/** A heap of three puffs, flat underneath, laid in courses like everything else. */
		private void cloud(Dresser d, int x, int y, int z, double r) {
			for (int p = 0; p < 3; p++) {
				int px = x + (p == 1 ? -5 : p == 2 ? 6 : 0), pz = z + (p == 2 ? 3 : p == 1 ? -2 : 0);
				double pr = r * (p == 0 ? 1 : 0.7);
				int thick = (int) (pr * 0.8);
				for (int i = 0; i <= thick; i++) {
					double u = i / (double) thick;
					d.disc(px, y + i, pz, pr * Math.sqrt(1 - u * u * 0.9), false, Math.floorMod(i, 3) == 2 ? line : brick);
				}
			}
		}

		@Override
		public void dress(Dresser d) {
			for (int gx = Math.floorDiv(d.x0, CELL); gx <= Math.floorDiv(d.x0 + 15, CELL); gx++) {
				for (int gz = Math.floorDiv(d.z0, CELL); gz <= Math.floorDiv(d.z0 + 15, CELL); gz++) {
					house(d, gx, gz);
				}
			}
			d.scatter(0.1, -1, (x, y, z) -> stack(d, x, y, z, d.range(20, 60)));
			d.scatter(0.9, 3, (x, y, z) -> cloud(d, x, y + d.range(60, 110), z, d.range(5.0, 8.0)));
			d.scatter(0.12, -1, (x, y, z) -> cloud(d, x, y + d.range(70, 120), z, d.range(5.0, 8.0)));
			d.scatter(0.15, 3, (x, y, z) -> d.arch(x, y, z, d.range(0.0, Math.PI), d.range(10.0, 16.0), d.range(8.0, 13.0), 2.0, brick));
			d.scatter(0.5, 0, (x, y, z) -> pallet(d, x, y, z));
			d.scatter(0.2, 2, (x, y, z) -> scaffold(d, x, y, z, d.range(8, 20)));
			d.scatter(0.4, 3, (x, y, z) -> pallet(d, x, y, z));
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		kit.block("laid_brick", "Laid Brick", 1.4, 0, "Every one of it is the same brick. Count them and it comes to one.");
		kit.block("wet_mortar", "Wet Mortar", 0.4, 0, "Not set. It has been not set for a very long time.");
		kit.block("trodden_mortar", "Trodden Mortar", 0.4, 0, "A boot went through here. The print is a little deeper than the boot.");
		kit.block("soot_brick", "Soot Brick", 1.6, 0, "The black of a flue. It was never lit and it is black all through.");
		kit.ore("fireclay", "Fireclay", 0, -20, 140, 0, Items.BRICK, "Clay that was told what to be and agreed.");
		kit.ore("slaked_lime", "Slaked Lime", 1, -40, 120, 0, Items.BONE_MEAL, "What makes the mortar bind. It has not bound anything yet.");
		kit.ore("clinker", "Clinker", 2, -64, 40, 3, Items.AMETHYST_SHARD, "A brick fired too long. It came out blue and glassy and still warm.");
		kit.ore("brick_bloom", "Brick Bloom", 3, -64, 0, 1, Items.IRON_NUGGET, "The white fur that grows on a wall that has been damp. This wall was always damp.");
		kit.part("gaffers_plumb", "The Gaffer's Plumb", Items.LEAD, "A lead bob on a cord. Hold it and everything you can see is slightly out of true.");

		kit.armour("bondwork", "Bondwork", new String[] {"Chimney Pot", "Running Bond Plate", "Damp Course Greaves", "Footing Boots"}, 0xB5503A, 1.0,
				"Brick laid in courses, every joint covering the one below. A chimney pot for a hat. It does not move and it asks you not to.", DEFENSE, 60, HEALTH, 25)
			.two("Pointed. +40 Defense and +25 Strength.", DEFENSE, 40, STRENGTH, 25)
			.four("Setting: stand still for two seconds and the mortar goes off. You have 140 more Defense until you move. Every fifth hit on one enemy within eight seconds is a header and cuts it for 380.", HEALTH, 40)
			.always(player -> {
				double[] was = STILL.computeIfAbsent(player.getUUID(), key -> new double[] {player.getX(), player.getY(), player.getZ(), Tasks.tick()});
				if (player.position().distanceToSqr(was[0], was[1], was[2]) > 0.04) {
					was[0] = player.getX();
					was[1] = player.getY();
					was[2] = player.getZ();
					was[3] = Tasks.tick();
				} else if (Tasks.tick() - was[3] >= 40) {
					act.buff(player, "bondwork_set", 1.5, DEFENSE, 140);
				}
			})
			.on(1, Kit.onHit("Header", 0, "With the whole set worn, every fifth hit on one enemy within eight seconds is a header and cuts it for 380.", (player, target) -> {
				if (Gear.setForm(player, "bondwork") <= 0) {
					return;
				}
				long now = Tasks.tick();
				long[] run = COURSES.computeIfAbsent(player.getUUID(), key -> new long[3]);
				if (run[0] != target.getId() || now - run[2] > 160) {
					run[0] = target.getId();
					run[1] = 0;
				}
				run[1]++;
				run[2] = now;
				Acts.sound(player, "block.stone.hit", 1.0, 0.7 + run[1] * 0.1);
				if (run[1] >= 5) {
					run[1] = 0;
					act.strike(player, target, 380);
					Sfx.burst(player.level(), target.getEyePosition(), ParticleTypes.CLOUD, 12, 0.2);
					Acts.sound(player, "block.gravel.break", 1.2, 0.6);
				}
			})).winged().make();

		kit.gear("pointing_trowel", "Pointing Trowel", ItemKind.SWORD, true, "A flat blade for finishing the joint. It has finished a great many and does not intend to stop.",
			List.of(Kit.click("Point the Joint", 55, 8, "Lunges eight blocks forward cutting everything in the way for 230. Where you stop the ground is pressed wet for five seconds and enemies in it are slowed.", player -> {
				ServerLevel level = player.level();
				act.lance(player, BRICK, 8, 2.4, 230);
				Acts.leap(player, 1.3, 0.15);
				Tasks.later(8, () -> Acts.patch(player, player.position(), LIME, 3.5, 100, each -> Acts.effect(each, MobEffects.SLOWNESS, 1.5, 3)));
				Acts.sound(level, player.position(), "entity.villager.work_mason", 1.2, 1.0);
			})), DAMAGE, 205, STRENGTH, 85, CRIT_DAMAGE, 50, INTELLIGENCE, 30);
		kit.gear("plumb_spear", "Plumb Spear", ItemKind.SPEAR, false, "A spear with a line hung off the point. It will only ever hit what is straight underneath.",
			List.of(Kit.click("Drop the Bob", 50, 7, "Marks a spot up to 16 blocks away. A second later a lead weight falls on it for 360 across a circle of three and a half blocks and holds everything it hits slow for three seconds.", player -> {
				Vec3 at = Acts.aim(player, 16);
				act.blast(player, at, DEEP, 3.5, 24, 360, hit -> {
					hit.forEach(each -> Acts.effect(each, MobEffects.SLOWNESS, 3, 2));
					Acts.sound(player.level(), at, "block.anvil.land", 1.2, 0.7);
				});
			})), DAMAGE, 182, STRENGTH, 85, SPEED, 8);
		kit.gear("chalk_bow", "Chalk Line Bow", ItemKind.BOW, false, "Strung with a snapped line. Whatever it hits gets a straight white mark across it.",
			List.of(Kit.onHit("Snap the Line", 0, "A struck enemy is marked for six seconds and glows. Every hit on a marked enemy cuts it for 170 more.", (player, target) -> {
				long now = Tasks.tick();
				CHALKED.values().removeIf(until -> until < now);
				Long until = CHALKED.put(target, now + 120);
				if (until != null) {
					act.strike(player, target, 170);
					Beam.fire(player.level(), player.getEyePosition(), target.getBoundingBox().getCenter(), new Beam.Options(LIME, 0.06f, 6, false));
				} else {
					Acts.effect(target, MobEffects.GLOWING, 6, 0);
				}
				Acts.sound(player, "block.gravel.hit", 1.0, 1.4);
			})), DAMAGE, 172, STRENGTH, 75, CRIT_CHANCE, 12);
		kit.gear("club_hammer", "Club Hammer", ItemKind.MACE, false, "Two pounds of square face and nothing else. It does not do anything clever and nothing it hits is clever back.",
			List.of(Kit.click("Lay a Course", 55, 8, "Three cracks run out in a line, four, eight and twelve blocks ahead. Each erupts for 230 and the last one throws everything high.", player -> {
				Vec3 way = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				for (int i = 1; i <= 3; i++) {
					Vec3 at = player.position().add(way.scale(4 * i));
					boolean last = i == 3;
					act.eruption(player, at, BRICK, 2.8, 6 * i, 230, Blk.of("cc:laid_brick"), hit -> {
						if (last) {
							hit.forEach(each -> {
								if (!Gear.resistsControl(each)) {
									each.setDeltaMovement(0, 1.0, 0);
									each.needsSync = true;
								}
							});
						}
					});
				}
			})), DAMAGE, 240, STRENGTH, 100, DEFENSE, 25);
		kit.gear("mortar_hawk", "Mortar Hawk", ItemKind.STAFF, false, "A board on a stick with a heap of wet mortar on it, held up by the one who is never asked to put it down.",
			List.of(Kit.click("Slop", 70, 10, "Throws a lump of wet mortar up to 14 blocks. It lands as a pool seven blocks wide for six seconds that cuts enemies in it for 60 a second and holds them slow.", player -> {
				ServerLevel level = player.level();
				Vec3 at = Acts.aim(player, 14);
				Telegraph.circle(level, at, 3.5, 120, LIME);
				Tasks.Handle pool = Tasks.every(20, () -> Gear.nearby(level, at, 3.5, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 60);
					Acts.effect(each, MobEffects.SLOWNESS, 2, 3);
				}));
				Tasks.later(120, pool::cancel);
				Acts.sound(level, at, "block.gravel.break", 1.2, 0.5);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "bolster_pick", "Bolster Pick", "A chisel for cutting brick clean. It will cut anything else the same way, in two.", null, STRENGTH, 12);
		kit.tool(ItemKind.TOOL_AXE, "scutch_axe", "Scutch Axe", "A brick axe. Wood is a little soft for it and it is gentle.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "mortar_spade", "Mortar Spade", "For turning the heap before it goes off. It has never gone off.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "drag_rake", "Drag Rake", "Draws the ground out in lines. The lines are very straight and a little too long.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "course_line", "Course Line", "A line with a lead on the end of it. What comes up is always directly below where you stood.", null, INTELLIGENCE, 20);

		kit.charm("half_brick", "Half Brick", Items.BRICK, "For filling the gap at the end of a course. The gap was never there.",
			"While you are under cover with no sky above you have 80 more Defense.", player -> {
				if (!player.level().canSeeSky(player.blockPosition())) {
					act.buff(player, "half_brick", 1, DEFENSE, 80);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("tea_tin", "Tea Tin", Items.COCOA_BEANS, "It says tea on the lid. It is the right tin. What is in it is for the one who was here.",
			"Every ten seconds you mend 1.5% of your health.", player -> {
				if (Acts.every(player, "tea_tin", 20)) {
					Acts.heal(player, 0.015);
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("builders_tea", "Builder's Tea", Items.HONEY_BOTTLE, "Strong enough to hold a spoon and the colour of a brick. It has been stewed since the first course.", "Drink",
			"Gives 60 more Strength and 25 more Speed for 30 seconds.", 40, player -> act.buff(player, "builders_tea", 30, STRENGTH, 60, SPEED, 25), "minecraft:glass_bottle", 1, "minecraft:sugar", 1);
		kit.food("doorstep_roll", "Doorstep Roll", Items.BREAD, "Two slices thick enough to hold a door open. The filling is not mentioned.", "Eat",
			"Heals 30% of your health and gives 50 more Defense for 20 seconds.", 25, player -> {
				Acts.heal(player, 0.3);
				act.buff(player, "doorstep_roll", 20, DEFENSE, 50);
			}, "minecraft:bread", 2, "minecraft:cooked_porkchop", 1);
		kit.odd("propped_brick", "The Propping Brick", Items.BRICK, "It held a door open that was never shut. It is warmer than a brick should be and it will not be moved.",
			Kit.click("Prop Open", 0, 30, "For six seconds you stand where you are put. You have 300 more Defense and walk slowly.", player -> {
				act.buff(player, "propped_brick", 6, DEFENSE, 300);
				Acts.effect(player, MobEffects.SLOWNESS, 6, 1);
				Acts.sound(player, "block.stone.place", 1.2, 0.5);
			}));

		creatures(kit);
		site("onebrick_chimney_row", "The Chimney Row", 4, "onebrick_hodman", "onebrick_hodman", "onebrick_sweep");
		site("onebrick_tally_shed", "The Tally Shed", 3, "onebrick_sweep", "onebrick_hodman", "onebrick_hodman");
		site("onebrick_mixer", "Mixer Two", 3, "onebrick_hodman", "onebrick_hodman", "onebrick_clerk");
		kit.loot("onebrick_chimney_row", Loot.drop("minecraft:brick", 4, 12, 0.7), Loot.drop("builders_tea", 1, 2, 0.5), Loot.rare("half_brick", 0.02));
		kit.loot("onebrick_tally_shed", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("doorstep_roll", 1, 3, 0.6), Loot.rare("tea_tin", 0.02));
		kit.loot("onebrick_mixer", Loot.drop("minecraft:clay_ball", 4, 12, 0.7), Loot.drop("minecraft:iron_ingot", 2, 6, 0.6), Loot.drop("doorstep_roll", 1, 2, 0.5), Loot.rare("half_brick", 0.02));
		kit.loot("onebrick_top_course", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("builders_tea", 2, 4, 0.8));
		kit.loot("onebrick_subject", Loot.rare("propped_brick", 1.0), Loot.drop("minecraft:brick", 8, 16, 1.0));
		kit.loot("onebrick_thin_point", Loot.drop("minecraft:paper", 2, 5, 0.9), Loot.drop("builders_tea", 1, 1, 0.5));
		kit.loot("onebrick_post", Loot.drop("builders_tea", 2, 4, 1.0), Loot.drop("doorstep_roll", 2, 4, 1.0), Loot.drop("minecraft:brick", 8, 16, 1.0));
	}

	private void creatures(Kit kit) {
		hodman = kit.creature(MobType.define("onebrick_hodman", EntityTypes.ZOMBIE).name("Hodman").hp(24).speed(0.9).every(60, mob -> {
			// It carries a load up a ladder that is not there. Near anybody it sets the load down, with a warning, and takes it up again.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 36) {
				Vec3 at = mob.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 2.8, 30, BRICK).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 2.8) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.07).knockback(0));
					}
				});
				Acts.sound(mob, "block.gravel.break", 1.0, 0.7);
			}
		}), Look.suit("onebrick_hodman").withHead());
		sweep = kit.creature(MobType.define("onebrick_sweep", EntityTypes.STRAY).name("Sweep").hp(20).equip(EquipmentSlot.MAINHAND, "minecraft:bow").every(80, mob -> {
			// It shakes out its brushes. The soot is a long way past the point where it could have come from.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 49) {
				Sfx.burst((ServerLevel) mob.level(), mob.position().add(0, 1, 0), ParticleTypes.LARGE_SMOKE, 14, 0.1);
				Acts.effect(player, MobEffects.BLINDNESS, 1.5, 0);
				Acts.sound(mob, "block.wool.hit", 1.0, 0.6);
			}
		}), Look.suit("onebrick_sweep").withHead());
		MobType clerk = kit.creature(MobType.define("onebrick_clerk", EntityTypes.VINDICATOR).name("Clerk of Works").hp(46).speed(1.1).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:book").every(50, mob -> {
				// It finds something wrong with where you are standing, says so, and stamps it.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 16 && player.distanceToSqr(mob) < 784) {
					Vec3 at = player.position();
					Telegraph.circle((ServerLevel) mob.level(), at, 3, 36, DEEP).onFire(() -> {
						if (player.isAlive() && player.position().distanceTo(at) <= 3) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.12).knockback(0));
						}
						Acts.sound(mob, "block.anvil.place", 1.2, 0.8);
					});
					Acts.sound(mob, "entity.villager.no", 1.2, 0.7);
				}
			}), Look.suit("onebrick_clerk").withHead());
		local(hodman, 6);
		local(sweep, 4);
		hunter(clerk);
		gaffer = kit.creature(CopyBoss.body("onebrick_gaffer", "The Gaffer", EntityTypes.ZOMBIE, 2.6), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new Gaffer(this, level, centre, participants);
	}

	/**
	 * The Gaffer: the one who was told to watch the lay and was never told it had finished. It lays a course across the floor with
	 * one brick left out, drops its plumb on everyone, flings mortar that slows, squares the floor with four arms and, once it
	 * has had enough, tops the whole place out in a spiral.
	 */
	private static final class Gaffer extends CopyBoss {
		Gaffer(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, gaffer, level, centre, participants, rare("half_brick", 0.08), rare("tea_tin", 0.04));
			basicAttack(pct(9), 1.7);
			move(layCourse(), 1.6, 12);
			move(circles("Plumb Drop", DEEP, 3.4, 20, Blk.of("cc:soot_brick"), target -> everyone()), 1.4, 10);
			move(slop(), 1.5, 11);
			move(lanes("Set Square", LIME, 2.0, 18, target -> {
				double turn = boss().getRandom().nextDouble() * Math.PI / 2;
				List<Vec3> ends = new ArrayList<>();
				for (int k = 0; k < 4; k++) {
					ends.add(boss().position());
					ends.add(boss().position().add(Math.cos(turn + k * Math.PI / 2) * 30, 0, Math.sin(turn + k * Math.PI / 2) * 30));
				}
				return ends;
			}), 1.5, 9);
			move(toppingOut().fromPhase(2), 2.0, 22);
			phase(0.6, () -> {
				say("&7The Gaffer checks the line. It is a little out. It checks it again.");
				call(hodman, 2, 9);
			});
			phase(0.3, () -> {
				say("&cSomeone is shouting about the roof and it is a long way off.");
				call(sweep, 2, 9);
			});
		}

		/** Five courses are laid across the floor, one after another. One course is left out. Be in the gap when its turn comes. */
		private Move layCourse() {
			return Move.of("Lay a Course", (fight, target, windup) -> {
				Vec3 mid = centre();
				int gap = boss().getRandom().nextInt(5);
				for (int i = 0; i < 5; i++) {
					if (i == gap) {
						continue;
					}
					double z = (i - 2) * 8;
					Telegraph mark = Telegraph.line(level(), mid.add(-26, 0, z), mid.add(26, 0, z), 3.0, windup + i * 14, BRICK);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(16), 0.7, mid);
						Acts.sound(boss(), "block.stone.place", 1.5, 0.6);
					});
				}
			});
		}

		/** Three lumps land round each person. Whoever is caught is cut and held slow. */
		private Move slop() {
			return Move.of("Slop", (fight, target, windup) -> {
				for (ServerPlayer player : fight.present()) {
					for (int k = 0; k < 3; k++) {
						Vec3 at = player.position().add((boss().getRandom().nextDouble() - 0.5) * 12, 0, (boss().getRandom().nextDouble() - 0.5) * 12);
						Telegraph mark = Telegraph.circle(level(), at, 3.2, windup + k * 8, LIME);
						fight.mark(mark, () -> {
							fight.hit(mark, pct(12), 0.2, at);
							for (ServerPlayer each : fight.present()) {
								if (each.position().distanceTo(at) <= 3.2) {
									Acts.effect(each, MobEffects.SLOWNESS, 3, 1);
								}
							}
							Acts.sound(boss(), "block.gravel.break", 1.5, 0.5);
						});
					}
				}
			});
		}

		/** A grid of cells falls from the middle out, one every few ticks, the way a stack goes up. */
		private Move toppingOut() {
			return Move.of("Topping Out", (fight, target, windup) -> {
				Vec3 mid = centre();
				List<int[]> cells = new ArrayList<>();
				for (int i = -2; i <= 2; i++) {
					for (int j = -2; j <= 2; j++) {
						cells.add(new int[] {i, j});
					}
				}
				cells.sort(Comparator.<int[]>comparingInt(a -> Math.max(Math.abs(a[0]), Math.abs(a[1]))).thenComparingDouble(a -> Math.atan2(a[1], a[0])));
				for (int n = 0; n < cells.size(); n++) {
					Vec3 at = mid.add(cells.get(n)[0] * 9, 0, cells.get(n)[1] * 9);
					Telegraph mark = Telegraph.circle(level(), at, 3.8, windup + n * 4, DEEP);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(13), 0.5, at);
						Acts.sound(boss(), "block.stone.place", 1.0, 0.5);
					});
				}
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState brick = Blk.of("cc:laid_brick"), soot = Blk.of("cc:soot_brick"), line = Blk.of("light_gray_terracotta"), hat = Blk.of("yellow_concrete"), black = Blk.of("black_concrete"),
				lamp = Blk.of("sea_lantern"), pole = Blk.of("dark_oak_fence"), lead = Blk.of("iron_block"), cord = Blk.of("iron_bars");
			Body body = Body.on(boss())
				.block(brick, -0.95, 0.5, 0, 1.3f, 1.0f, 2.2f).block(brick, 0.95, 0.5, 0, 1.3f, 1.0f, 2.2f)
				.block(soot, 0, 1.4, 0, 2.6f, 0.8f, 2.0f);
			for (int i = 0; i < 6; i++) {
				double sway = (i % 2 == 0 ? 0.15 : -0.15);
				body.block(i % 3 == 2 ? line : brick, sway, 2.2 + i * 0.85, 0, 3.0f - i * 0.1f, 0.85f, 2.2f - i * 0.05f);
			}
			body.block(black, 0, 6.6, 1.1, 1.8f, 0.5f, 0.12f).block(lamp, -0.45, 6.6, 1.15, 0.3f, 0.2f, 0.08f).block(lamp, 0.45, 6.6, 1.15, 0.3f, 0.2f, 0.08f)
				.block(soot, 0, 7.6, 0, 2.2f, 1.2f, 1.8f).block(hat, 0, 8.45, 0, 2.8f, 0.5f, 2.6f).block(hat, 0, 8.9, 0, 1.6f, 0.5f, 1.6f)
				.block(pole, -2.2, 5.2, 0.4, 0.3f, 4.2f, 0.3f, 20f).block(pole, 2.2, 5.2, 0.4, 0.3f, 4.2f, 0.3f, -20f)
				.block(cord, 2.8, 2.6, 0.8, 0.12f, 3.2f, 0.12f).block(lead, 2.8, 0.9, 0.8, 0.7f, 0.9f, 0.7f);
			body.start();
			onCleanup(body::stop);
		}
	}
}
