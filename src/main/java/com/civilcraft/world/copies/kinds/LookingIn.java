package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.mobs.Loot;
import com.civilcraft.mobs.MobTiers;
import com.civilcraft.mobs.MobType;
import com.civilcraft.mobs.Mobs;
import com.civilcraft.mobs.boss.BossFight;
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
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyBoss;
import com.civilcraft.world.copies.Kit;
import com.civilcraft.world.copies.Notice;
import com.civilcraft.world.copies.Landing;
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
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Copy F2, Looking In. Subject: the eye at the other side of the spyhole in E2. The sky is an iris with a black pupil hung in it, the ground
 * is white and wet and the rivers run red. The one thing only this copy does is the gaze: the pupil rests on one patch of ground at a time,
 * the stone there goes thin and ore shows through it, and standing in it is noticed. Every two minutes the world blinks and everyone
 * comes out of the dark facing another way.
 */
public final class LookingIn extends Copy {
	private static final String[] PARTS = {"sclera", "vein_fields", "lash_wood", "tear_flats"};
	private static final String[] ORES = {"lookingin_iriscopper", "lookingin_tearsalt", "lookingin_lashcoal", "lookingin_pupilblack"};
	private static final int BLINK = 2400;
	private static final double GAZED = 0.5;
	private static final int WET = 0xA82430;
	private static final int PALE = 0xE8E0A0;
	private static final int DARK = 0x2C282C;
	private static final int SKIN = 0xD89C88;
	private static final int TEAR = 0x9FD8F0;
	private static final String LOCAL_TAG = "cc_copy_local";
	private static final String HUNTER_TAG = "cc_copy_hunter";
	private static final Map<UUID, Long> BLINKED = new HashMap<>();
	private static final Map<UUID, Long> SHUT_AT = new HashMap<>();
	private static final Map<UUID, Integer> STARED = new HashMap<>();
	private static final Map<UUID, Integer> PICKS = new HashMap<>();
	private static final Gaze GAZE = new Gaze();
	private static Acts acts;
	private static Eye ground;
	private static MobType floater;
	private static MobType stye;
	private static MobType lashling;
	private static MobType lookout;
	private static MobType body;

	public LookingIn() {
		super(Letter.F, 2, "Looking In", 0x9C6B3E);
	}

	@Override
	public String subject() {
		return "the eye at the other side of the spyhole, E-2. Owner not identified";
	}

	@Override
	public String subjectPlace() {
		return "lookingin_the_eye";
	}

	@Override
	public String thinPointPlace() {
		return "lookingin_ring_hole";
	}

	@Override
	public String postPlace() {
		return "lookingin_post";
	}

	@Override
	public String arrival() {
		return "Reading: damp. The sky has just finished looking at somebody else.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:lookingin_conjunctiva", "cc:lookingin_sclera", "cc:lookingin_salt_crust");
	}

	@Override
	public String bossPlace() {
		return "lookingin_lid_room";
	}

	@Override
	public Land land(long seed, Ground original) {
		Eye eye = new Eye(seed);
		ground = eye;
		return eye;
	}

	// the gaze

	/** Where the pupil rests. It moves at every blink and the ore under it is shown while it stays. */
	private static final class Gaze {
		ServerLevel level;
		long bucket = Long.MIN_VALUE;
		double x;
		double z;
		int top;
		double radius = 14;
		long ringTick = -1;
		Scene sky;
		Scene lit;
	}

	private static boolean inGaze(ServerPlayer player) {
		return GAZE.level == player.level() && Math.hypot(player.getX() - GAZE.x, player.getZ() - GAZE.z) <= GAZE.radius;
	}

	/** The pupil moves to a new patch within forty blocks of somebody. The old patch goes quiet. */
	private static void rest(ServerLevel level, ServerPlayer player, long bucket) {
		for (Scene old : new Scene[] {GAZE.sky, GAZE.lit}) {
			if (old != null && !old.isEnded()) {
				old.stop();
			}
		}
		GAZE.sky = null;
		GAZE.lit = null;
		double angle = level.getRandom().nextDouble() * Math.PI * 2, far = 22 + level.getRandom().nextDouble() * 20;
		GAZE.level = level;
		GAZE.bucket = bucket;
		GAZE.x = Math.floor(player.getX() + Math.cos(angle) * far);
		GAZE.z = Math.floor(player.getZ() + Math.sin(angle) * far);
		GAZE.top = ground == null ? player.getBlockY() : ground.surface((int) GAZE.x, (int) GAZE.z);
		try {
			pupil(level);
			shine(level);
		} catch (RuntimeException ignored) {
			// A picture that fails to draw must not stop the copy from working.
		}
	}

	/** A black eight sided pupil hung in the sky over the patch, ringed by green and brown, so you can see where it is looking. */
	private static void pupil(ServerLevel level) {
		Scene scene = Scene.at(level, new Vec3(GAZE.x + 0.5, GAZE.top + 46, GAZE.z + 0.5)).budget(SceneVfx.Kind.ESSENTIAL, 6);
		BlockState black = Blk.of("black_concrete"), green = Blk.of("green_concrete"), brown = Blk.of("brown_concrete");
		for (int i = 0; i < 2; i++) {
			float turn = 45 * i;
			scene.add(Displays.fullBright(Displays.block(black, Xf.at(0, 0.2, 0).rotY(turn).scale(26f, 0.6f, 26f).centered())));
			scene.add(Displays.fullBright(Displays.block(green, Xf.at(0, 0, 0).rotY(turn).scale(44f, 0.6f, 44f).centered())));
			scene.add(Displays.fullBright(Displays.block(brown, Xf.at(0, -0.2, 0).rotY(turn).scale(66f, 0.6f, 66f).centered())));
		}
		GAZE.sky = scene.lifetime(BLINK).start();
	}

	/** Outlines every ore of the copy inside the patch, down to thirty blocks under the ground, so it shows through the stone. */
	private static void shine(ServerLevel level) {
		if (ground == null) {
			return;
		}
		List<BlockState> ores = new ArrayList<>();
		for (String id : ORES) {
			ores.add(Blk.of("cc:" + id + "_ore"));
		}
		List<BlockPos> found = new ArrayList<>();
		int centreX = (int) GAZE.x, centreZ = (int) GAZE.z, reach = (int) GAZE.radius;
		for (int dx = -reach; dx <= reach && found.size() < 60; dx++) {
			for (int dz = -reach; dz <= reach && found.size() < 60; dz++) {
				if (dx * dx + dz * dz > reach * reach) {
					continue;
				}
				int top = ground.surface(centreX + dx, centreZ + dz);
				for (int y = top - 1; y >= top - 30; y--) {
					BlockPos pos = new BlockPos(centreX + dx, y, centreZ + dz);
					if (!level.hasChunkAt(pos)) {
						break;
					}
					BlockState state = level.getBlockState(pos);
					for (BlockState ore : ores) {
						if (state.getBlock() == ore.getBlock()) {
							found.add(pos);
						}
					}
				}
			}
		}
		if (found.isEmpty()) {
			return;
		}
		Vec3 origin = new Vec3(GAZE.x + 0.5, GAZE.top, GAZE.z + 0.5);
		Scene scene = Scene.at(level, origin).budget(SceneVfx.Kind.COSMETIC, found.size());
		for (BlockPos pos : found) {
			BlockState state = level.getBlockState(pos);
			scene.add(Displays.glow(Displays.fullBright(Displays.block(state, Xf.at(pos.getX() + 0.5 - origin.x, pos.getY() + 0.5 - origin.y, pos.getZ() + 0.5 - origin.z).scale(1.02f).centered())), PALE));
		}
		GAZE.lit = scene.lifetime(BLINK).start();
	}

	private static boolean fighting(ServerPlayer player) {
		return BossFight.active().stream().anyMatch(fight -> fight.level() == player.level() && fight.present().contains(player));
	}

	/** Everything goes black for two seconds and when it is light again nobody is facing the way they were. */
	private static void blink(ServerPlayer player, ServerLevel level) {
		SHUT_AT.put(player.getUUID(), level.getGameTime());
		Acts.effect(player, MobEffects.BLINDNESS, 2.2, 1);
		Acts.effect(player, MobEffects.DARKNESS, 2.5, 1);
		Acts.sound(player, "block.iron_trapdoor.close", 1.4, 0.6);
		Tasks.later(40, () -> {
			if (!player.isAlive() || player.level() != level) {
				return;
			}
			float turn = (70 + level.getRandom().nextFloat() * 110) * (level.getRandom().nextBoolean() ? 1 : -1);
			player.teleportTo(level, player.getX(), player.getY(), player.getZ(), Set.of(), player.getYRot() + turn, player.getXRot(), true);
			Acts.sound(player, "block.iron_trapdoor.open", 1.2, 0.8);
		});
	}

	/** Every red river in reach runs toward you for six seconds, in streaks and in the water, and then goes back to what it was doing. */
	private static void riversIn(ServerPlayer player, ServerLevel level) {
		Acts.sound(player, "block.pointed_dripstone.drip_water", 1.2, 0.5);
		Tasks.Handle run = Tasks.every(5, () -> {
			if (!player.isAlive() || player.level() != level || ground == null) {
				return;
			}
			Vec3 here = player.position();
			for (int i = 0; i < 18; i++) {
				double angle = level.getRandom().nextDouble() * Math.PI * 2, far = 8 + level.getRandom().nextDouble() * 34;
				int x = (int) Math.floor(here.x + Math.cos(angle) * far), z = (int) Math.floor(here.z + Math.sin(angle) * far);
				if (!ground.river(x, z)) {
					continue;
				}
				double y = ground.waterTop(x, z) + 0.3;
				Vec3 way = here.subtract(x + 0.5, y, z + 0.5).normalize().scale(0.5);
				level.sendParticles(ParticleTypes.CRIMSON_SPORE, x + 0.5, y, z + 0.5, 0, way.x, 0.02, way.z, 1.0);
			}
			for (LivingEntity each : level.getEntitiesOfClass(LivingEntity.class, new AABB(here, here).inflate(40), mob -> !(mob instanceof ServerPlayer) && mob.isInWater())) {
				Vec3 way = here.subtract(each.position());
				if (way.lengthSqr() > 4) {
					way = way.normalize().scale(0.35);
					each.setDeltaMovement(way.x, each.getDeltaMovement().y, way.z);
					each.needsSync = true;
				}
			}
		});
		Tasks.later(120, run::cancel);
	}

	/** A tear as wide as a lake rolls across the land beside you and leaves salt where it went. */
	private static void tear(ServerPlayer player, ServerLevel level) {
		if (ground == null) {
			return;
		}
		double a = level.getRandom().nextDouble() * Math.PI * 2, ca = Math.cos(a), sa = Math.sin(a);
		Vec3 here = player.position(), side = new Vec3(-sa, 0, ca).scale(18);
		Vec3 from = here.add(ca * 60, 0, sa * 60).add(side), to = here.add(-ca * 60, 0, -sa * 60).add(side);
		BlockState sclera = Blk.of("cc:lookingin_sclera"), salt = Blk.of("cc:lookingin_salt_crust");
		int[] step = {0};
		Tasks.Handle[] run = new Tasks.Handle[1];
		run[0] = Tasks.every(4, () -> {
			double t = step[0] / 40.0;
			Vec3 at = from.add(to.subtract(from).scale(t));
			int x = (int) Math.floor(at.x), z = (int) Math.floor(at.z);
			double y = ground.surface(x, z) + 1;
			Sfx.circle(level, new Vec3(at.x, y + 0.4, at.z), 9, ParticleTypes.SPLASH, 40);
			level.sendParticles(ParticleTypes.FALLING_WATER, at.x, y + 6, at.z, 40, 5, 1.5, 5, 0.1);
			if (step[0] % 3 == 0) {
				Acts.sound(level, new Vec3(at.x, y, at.z), "block.pointed_dripstone.drip_water", 1.5, 0.5);
			}
			for (int i = 0; i < 8; i++) {
				int px = x + level.getRandom().nextInt(15) - 7, pz = z + level.getRandom().nextInt(15) - 7;
				BlockPos pos = new BlockPos(px, ground.surface(px, pz), pz);
				if (level.hasChunkAt(pos) && level.getBlockState(pos).getBlock() == sclera.getBlock()) {
					level.setBlock(pos, salt, 3);
				}
			}
			if (++step[0] > 40) {
				run[0].cancel();
			}
		});
	}

	/** Puts the copy's hunter behind somebody who has stood in the gaze too long. */
	private void send(ServerPlayer player, ServerLevel level) {
		if (lookout == null) {
			return;
		}
		int near = level.getEntitiesOfClass(Mob.class, new AABB(player.blockPosition()).inflate(48), mob -> mob.entityTags().contains(HUNTER_TAG)).size();
		if (near >= 3) {
			return;
		}
		double angle = Math.toRadians(player.getYRot() - 90 + (level.getRandom().nextDouble() - 0.5) * 60);
		BlockPos spot = Landing.near(level, (int) (player.getX() + Math.cos(angle) * 20), (int) (player.getZ() + Math.sin(angle) * 20), 12, pos -> !pos.closerThan(player.blockPosition(), 8));
		if (spot == null) {
			return;
		}
		int mobLevel = Math.max(1, mobLevel() + level.getRandom().nextInt(5) - 2);
		Mob mob = Mobs.spawnConfigured(lookout, level, Vec3.atBottomCenterOf(spot), mobLevel, 4, MobTiers.maxHp(lookout.maxHp(), mobLevel, 4) * 3, lookout.damage(), lookout.scale());
		mob.addTag(LOCAL_TAG);
		mob.addTag(HUNTER_TAG);
		mob.setTarget(player);
		Acts.sound(player, "block.sculk_sensor.clicking", 1.2, 0.6);
	}

	/**
	 * The pupil moves and the world blinks every two minutes. Inside the patch the stone is thin, so you dig fast, and what is
	 * dug there is looked at: after ten seconds something is sent. Now and then something small goes wrong and nobody says what.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		long time = level.getGameTime(), bucket = time / BLINK;
		if (GAZE.level != level || GAZE.bucket != bucket) {
			rest(level, player, bucket);
		}
		UUID id = player.getUUID();
		Long seen = BLINKED.put(id, bucket);
		if (seen != null && seen != bucket && !fighting(player)) {
			blink(player, level);
		}
		if (inGaze(player)) {
			Acts.effect(player, MobEffects.HASTE, 3, 2);
			Notice.raise(player, GAZED);
			int n = STARED.merge(id, 1, Integer::sum);
			if (n >= 10 && n % 12 == 10) {
				send(player, level);
			}
		} else {
			STARED.remove(id);
		}
		if (GAZE.ringTick != time && ground != null && GAZE.level == level) {
			GAZE.ringTick = time;
			for (int i = 0; i < 40; i++) {
				double a = Math.PI * 2 * i / 40;
				int x = (int) Math.floor(GAZE.x + Math.cos(a) * GAZE.radius), z = (int) Math.floor(GAZE.z + Math.sin(a) * GAZE.radius);
				level.sendParticles(ParticleTypes.END_ROD, x + 0.5, ground.surface(x, z) + 1.4, z + 0.5, 1, 0, 0, 0, 0);
			}
		}
		int roll = level.getRandom().nextInt(700);
		if (roll < 2) {
			Acts.sound(level, player.position().add(0, 2.5, 0), "block.glass.hit", 1.2, 0.7);
		} else if (roll < 4) {
			riversIn(player, level);
		} else if (roll < 5) {
			tear(player, level);
		}
	}

	// the land

	/**
	 * Four kinds of ground in cells about 250 blocks across. Sclera is soft white rolling ground. Vein fields are low and bloodshot with
	 * a river every few hundred blocks. Lash wood is tall ground cut by gorges and by cracks you can fall down, with black lashes growing
	 * in clumps. Tear flats are a salt basin with clear pools in it. Red rivers cross all four, wide ones and thin ones.
	 */
	private static final class Eye extends Land {
		private static final int BASE = 84;
		private static final int WATER = 81;
		private static final int VALLEY = 82;
		private static final int BED = 77;
		private static final int GAP = 56;
		private static final int GAP_WATER = 60;
		private final BlockState sclera = b("cc:lookingin_sclera"), conj = b("cc:lookingin_conjunctiva"), salt = b("cc:lookingin_salt_crust"), lash = b("cc:lookingin_lash"),
			bed = b("bedrock"), water = b("water"), air = b("air"), brown = b("brown_concrete"), red = b("red_concrete");

		Eye(long seed) {
			super(seed);
		}

		@Override
		public int seaLevel() {
			return WATER + 1;
		}

		private static final class Spot {
			int kind;
			int top;
			int water = -1;
			boolean river;
		}

		private Spot at(int x, int z) {
			Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 250);
			Spot spot = new Spot();
			spot.kind = (int) (cell.roll(1) * 4);
			int kind = spot.kind;
			double blend = Noise.step(2, 50, cell.edge());
			double own = switch (kind) {
				case 0 -> BASE + 4 + 5 * Noise.layers(seed ^ 3, x, z, 80, 3);
				case 1 -> BASE - 1 + 2 * Noise.at(seed ^ 4, x, z, 30);
				case 2 -> BASE + 6 + 20 * Math.pow(Math.max(0, 0.5 + 0.5 * Noise.layers(seed ^ 5, x, z, 100, 3)), 1.5);
				default -> BASE - 6 + 1.2 * Noise.at(seed ^ 6, x, z, 24);
			};
			double h = Noise.mix(BASE, own, blend);
			double lo1 = Noise.mix(0.68, kind == 1 ? 0.5 : kind == 2 ? 0.8 : 0.68, blend), lo2 = Noise.mix(0.84, kind == 1 ? 0.7 : kind == 2 ? 0.95 : 0.84, blend);
			double s = Math.max((Noise.ridge(seed ^ 11, x, z, 130) - lo1) / (1 - lo1), (Noise.ridge(seed ^ 12, x, z, 62) - lo2) / (1 - lo2));
			if (s > 0) {
				h = Noise.mix(h, VALLEY, Noise.step(0, 0.2, s));
				h = Noise.mix(h, BED, Noise.step(0.2, 0.6, s));
				if (s >= 0.3) {
					spot.water = WATER;
					spot.river = true;
				}
			} else {
				double pond = kind == 3 ? Noise.step(0.25, 0.5, Noise.at(seed ^ 7, x, z, 70)) * blend : 0;
				if (pond > 0) {
					h = Noise.mix(h, BASE - 16, pond);
					if (pond > 0.4) {
						spot.water = BASE - 8;
					}
				}
				double crack = Noise.ridge(seed ^ 13, x, z, 48);
				if (crack > Noise.mix(0.85, kind == 2 ? 0.62 : 0.85, blend) && h > 70) {
					h = GAP;
					spot.water = GAP_WATER;
				}
			}
			spot.top = (int) Math.round(h);
			return spot;
		}

		@Override
		public int surface(int x, int z) {
			return at(x, z).top;
		}

		/** True where a red river runs deep enough to be water. */
		boolean river(int x, int z) {
			return at(x, z).river;
		}

		int waterTop(int x, int z) {
			Spot spot = at(x, z);
			return spot.water < 0 ? spot.top : spot.water;
		}

		@Override
		public int biome(int x, int z) {
			return (int) (Noise.cell(seed ^ 1, x, z, 250).roll(1) * 4);
		}

		@Override
		public void column(Column c) {
			Spot s = at(c.x, c.z);
			int top = s.top;
			c.set(c.minY, bed);
			c.fill(c.minY + 1, top, conj);
			for (int y = c.minY + 2; y < top - 4; y++) {
				if (Math.floorMod(y * 3 + (int) (c.x * 0.2 + c.z * 0.13), 17) == 0) {
					c.set(y, sclera);
				}
			}
			// Vessels: tunnels where two slow fields cross zero.
			for (int y = -40; y < top - 8; y += 4) {
				double a = Noise.at(seed ^ 31, c.x, y, c.z, 40), b = Noise.at(seed ^ 32, c.x, y, c.z, 40);
				if (Math.abs(a) < 0.06 && Math.abs(b) < 0.06) {
					c.fill(y, y + 3, air);
				}
			}
			switch (s.kind) {
				case 1 -> c.fill(top - 2, top, conj);
				case 3 -> c.fill(top - 4, top, salt);
				default -> c.fill(top - 3, top, sclera);
			}
			if (s.water > top) {
				c.fill(top + 1, s.water, water);
			}
		}

		@Override
		public void dress(Dresser d) {
			// Sclera: scraps of white ground hanging in the air, because nothing here is quite joined to anything.
			d.scatter(0.35, 0, (x, y, z) -> {
				int up = d.range(10, 22);
				d.blob(x, y + up, z, d.range(3.0, 6.0), 1.2, d.range(3.0, 6.0), 0.4, false, sclera);
				d.hang(x, y + up - 2, z, d.range(3, 7), lash);
			});
			d.scatter(0.5, 0, (x, y, z) -> d.spike(x, y, z, 1.0, d.range(7, 14), d.range(-4.0, 4.0), d.range(-4.0, 4.0), lash));
			// Vein fields: flat membranes and short red stalks.
			d.scatter(0.8, 1, (x, y, z) -> d.blob(x, y, z, d.range(4.0, 8.0), 1.0, d.range(4.0, 8.0), 0.3, false, conj));
			d.scatter(0.6, 1, (x, y, z) -> d.post(x, y, z, d.range(3, 7), red));
			// Lash wood: clumps of long black lashes leaning every way and a few curving right over.
			d.scatter(3.0, 2, (x, y, z) -> {
				for (int i = 0; i < 3; i++) {
					d.spike(x + d.range(-2, 2), y, z + d.range(-2, 2), 1.2, d.range(12, 28), d.range(-8.0, 8.0), d.range(-8.0, 8.0), lash);
				}
			});
			d.scatter(0.15, 2, (x, y, z) -> d.arch(x, y - 1, z, d.range(0.0, Math.PI), d.range(14.0, 24.0), d.range(8.0, 14.0), 1.2, lash));
			// Tear flats: salt pillars and the crust round their feet.
			d.scatter(0.4, 3, (x, y, z) -> d.spike(x, y - 1, z, 2.5, d.range(6, 12), d.range(-2.0, 2.0), d.range(-2.0, 2.0), salt));
			d.scatter(0.6, 3, (x, y, z) -> d.disc(x, y - 1, z, d.range(3.0, 6.0), false, salt));
			d.scatter(0.2, 3, (x, y, z) -> d.blob(x, y, z, 2.0, 1.4, 2.0, 0.3, false, brown));
		}
	}

	// the content

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("lookingin_sclera", "Sclera", 1.0, 0, "White and wet and a little too warm. It gives under your foot and comes back.");
		kit.block("lookingin_conjunctiva", "Conjunctiva", 1.3, 0, "Pink and veined. It is the part you only see when somebody pulls the lid.");
		kit.block("lookingin_salt_crust", "Tear Salt Crust", 0.9, 0, "What is left on the ground after a tear. It is dry and it tastes of the thing it was.");
		kit.block("lookingin_lash", "Lash", 0.6, 0, "Black and curved and thicker than your arm. It looks like hair and behaves as if it knows better.");
		kit.ore("lookingin_iriscopper", "Iriscopper", 0, -20, 140, 2, Items.COPPER_INGOT, "Copper in rings, the way the colour sits in the middle of an eye. It is faintly warm.");
		kit.ore("lookingin_tearsalt", "Tearsalt", 1, -40, 120, 0, Items.QUARTZ, "Salt that was water and kept the shape of the drop. It stings to hold.");
		kit.ore("lookingin_lashcoal", "Lashcoal", 2, -64, 40, 0, Items.COAL, "Dark curls of something burnt. It burns again with no smoke and a smell of hair.");
		kit.ore("lookingin_pupilblack", "Pupil Black", 3, -64, 0, 0, Items.NETHERITE_SCRAP, "A black that takes light in and gives none back. Look at it for long and it looks back.");
		kit.part("lookingin_lid_edge", "Edge of the Lid", Items.LEATHER, "The seam of the lid with its lashes still in. It closes slowly if you hold it.");

		kit.armour("lookingin_lidwatch", "Lidwatch", new String[] {"Lidded Helm", "Iris Plate", "Lash Greaves", "Wet Sabatons"}, 0xC78A79, 1.0,
				"Two heavy lids closed over the face with a green slit between them. An eye on the chest. Lashes along every edge.", DEFENSE, 30, INTELLIGENCE, 20)
			.two("Heavy Lids. +60 Defense and +30 Health.", DEFENSE, 60, HEALTH, 30)
			.four("Shut Eyes: when a hit takes more than a fifth of your health the lids come down. For two and a half seconds you take almost nothing and everything within four blocks is blinded and shoved back. Standing in the gaze gives you 120 more Defense.", STRENGTH, 40)
			.always(player -> {
				if (inGaze(player)) {
					act.buff(player, "lookingin_lidsdown", 3, DEFENSE, 120);
				}
			})
			.on(1, Kit.onHurt("Shut Eyes", 25, "With the whole set worn, a hit for more than a fifth of your health shuts the lids: 600 more Defense for two and a half seconds and everything within four blocks is blinded for three.", (player, attacker) -> {
				if (Gear.setForm(player, "lookingin_lidwatch") <= 0 || attacker == null) {
					return;
				}
				act.buff(player, "lookingin_shut", 2.5, DEFENSE, 600);
				Vec3 at = player.position();
				Gear.nearby(player.level(), at, 4, Gear.enemies(player)).forEach(each -> {
					Acts.effect(each, MobEffects.BLINDNESS, 3, 1);
					if (!Gear.resistsControl(each)) {
						Vec3 away = each.position().subtract(at).normalize();
						each.setDeltaMovement(away.x * 1.1, 0.3, away.z * 1.1);
						each.needsSync = true;
					}
				});
				Sfx.circle(player.level(), at.add(0, 0.3, 0), 4, ParticleTypes.CLOUD, 36);
				Acts.sound(player, "block.iron_trapdoor.close", 1.4, 0.7);
			}))
			.make();

		kit.gear("lookingin_shutter_blade", "Shutter Blade", ItemKind.SWORD, true, "Two plates and a slit of green between them. It clicks shut on whatever it meets.",
			List.of(Kit.click("Shutter", 60, 9, "A six block cone in front of you shuts. Everything in it is cut for 260, slowed hard for a second and a half and blinded for two seconds.", player -> {
				Vec3 at = player.position(), look = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				Gear.nearby(player.level(), at, 6, Gear.enemies(player)).stream().filter(each -> each.position().subtract(at).normalize().dot(look) > 0.3).forEach(each -> {
					act.strike(player, each, 260);
					Acts.effect(each, MobEffects.SLOWNESS, 1.5, 5);
					Acts.effect(each, MobEffects.BLINDNESS, 2, 1);
				});
				Sfx.burst(player.level(), at.add(look.scale(3)).add(0, 1, 0), ParticleTypes.SWEEP_ATTACK, 3, 1.2);
				Acts.sound(player, "block.iron_trapdoor.close", 1.3, 1.3);
			})), DAMAGE, 200, STRENGTH, 80, CRIT_DAMAGE, 45, SPEED, 6);
		kit.gear("lookingin_lash_pick", "Lash Pick", ItemKind.DAGGER, false, "Five lashes bound in a fan. Each has a different idea about which way to curl.",
			List.of(Kit.onHit("Eyelash", 0, "Every third hit leaves a lash in the target. It cuts for 80 five times over the next three seconds.", (player, target) -> {
				int n = PICKS.merge(player.getUUID(), 1, Integer::sum);
				if (n >= 3) {
					PICKS.put(player.getUUID(), 0);
					Tasks.Handle bleed = Tasks.every(12, () -> {
						if (target.isAlive()) {
							act.strike(player, target, 80);
						}
					});
					Tasks.later(60, bleed::cancel);
					Acts.sound(player, "entity.sheep.shear", 1.1, 1.5);
				}
			})), DAMAGE, 148, STRENGTH, 70, CRIT_CHANCE, 22, CRIT_DAMAGE, 62, SPEED, 12);
		kit.gear("lookingin_sightline", "Sightline", ItemKind.SPEAR, false, "A ring at the top of a pale shaft and a point run through the ring. Whatever is in the ring is the target.",
			List.of(Kit.click("Line of Sight", 70, 11, "A beam goes 22 blocks and takes everything on the line for 300. Whatever it takes glows for five seconds.", player -> {
				act.lance(player, PALE, 22, 1.2, 300).forEach(each -> Acts.effect(each, MobEffects.GLOWING, 5, 1));
				Acts.sound(player, "block.beacon.activate", 1.2, 1.8);
			})), DAMAGE, 176, STRENGTH, 88, SPEED, 10);
		kit.gear("lookingin_heavy_lid", "Heavy Lid", ItemKind.MACE, false, "A pink dome with a fringe of lashes hanging round the rim. It has been shut for a very long time.",
			List.of(Kit.click("Lid Drop", 80, 14, "A ring four and a half blocks wide is marked where you look. A second later the lid comes down. Everything inside is cut for 340 and held nearly still for two seconds.", player -> {
				Vec3 at = Acts.aim(player, 14);
				act.blast(player, at, SKIN, 4.5, 20, 340, hit -> hit.forEach(each -> Acts.effect(each, MobEffects.SLOWNESS, 2, 6)));
				Acts.sound(player, "block.anvil.land", 1.2, 0.6);
			})), DAMAGE, 232, STRENGTH, 100, DEFENSE, 30);
		kit.gear("lookingin_lashbow", "Lashbow", ItemKind.BOW, false, "Strung with something that is not string. It shoots in all the directions a lash could.",
			List.of(Kit.swing("Volley", 70, 10, "Five lashes land in a fan nine blocks out, spread across forty four degrees. Each is cut for 190 and the middle one lands first.", player -> {
				Vec3 at = player.position(), look = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				for (int i = -2; i <= 2; i++) {
					double a = Math.toRadians(i * 22);
					Vec3 way = new Vec3(look.x * Math.cos(a) - look.z * Math.sin(a), 0, look.x * Math.sin(a) + look.z * Math.cos(a));
					act.blast(player, at.add(way.scale(9)), DARK, 2.2, 10 + Math.abs(i) * 4, 190, hit -> {
					});
				}
				Acts.sound(player, "entity.sheep.shear", 1.2, 0.9);
			})), DAMAGE, 150, STRENGTH, 75, CRIT_CHANCE, 25, CRIT_DAMAGE, 55);

		kit.tool(ItemKind.PICKAXE, "lookingin_lens_pick", "Lens Pick", "A copper head set in black wood. It finds the thin place in the stone and keeps to it.", null, MINING_SPEED, 30, STRENGTH, 12);
		kit.tool(ItemKind.TOOL_AXE, "lookingin_lash_cutter", "Lash Cutter", "A broad blade for taking a lash off at the root. They grow back by morning.", null, FORAGING_FORTUNE, 25, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "lookingin_tear_scoop", "Tear Scoop", "A blue glass scoop for the salt. It is always a little wet.", null, MINING_FORTUNE, 20, DEFENSE, 12);
		kit.tool(ItemKind.HOE, "lookingin_stye_hook", "Stye Hook", "A black hook for lifting a swelling. Nobody should have to say what else it is for.", null, FARMING_FORTUNE, 25, HEALTH, 20);
		kit.tool(ItemKind.FISHING_ROD, "lookingin_optic_line", "Optic Line", "A thread that is almost invisible. It catches whatever looks up from the water.", null, FISHING_SPEED, 25, INTELLIGENCE, 18);

		kit.charm("lookingin_dark_glasses", "Dark Glasses", Items.DYE.black(), "Round and black and too big. They are better than nothing in a room that keeps closing its eyes.",
			"Blindness and Darkness are lifted from you as soon as they land.", player -> {
				if (player.hasEffect(MobEffects.BLINDNESS)) {
					player.removeEffect(MobEffects.BLINDNESS);
				}
				if (player.hasEffect(MobEffects.DARKNESS)) {
					player.removeEffect(MobEffects.DARKNESS);
				}
			}, INTELLIGENCE, 40, DEFENSE, 12);
		kit.charm("lookingin_salt_cellar", "Salt Cellar", Items.GLOWSTONE_DUST, "Full of the stuff that tears leave. It does not run out and it does not pour.",
			"Within five seconds of the world blinking you mend 30% of your health, once each time.", player -> {
				Long at = SHUT_AT.get(player.getUUID());
				if (at != null && player.level().getGameTime() - at < 100) {
					SHUT_AT.remove(player.getUUID());
					Acts.heal(player, 0.3);
					Acts.sound(player, "block.amethyst_block.chime", 1.2, 1.4);
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("lookingin_salt_tablet", "Salt Tablet", Items.SUGAR, "Pressed from a tear that was not wasted. It tastes of the sea and of being sorry.", "Eat",
			"Heals 20% of your health and gives 50 more Strength and 30 more Defense for 25 seconds.", 25, player -> {
				Acts.heal(player, 0.2);
				act.buff(player, "lookingin_salt_tablet", 25, STRENGTH, 50, DEFENSE, 30);
			}, "minecraft:sugar", 1, "minecraft:bone_meal", 1);
		kit.food("lookingin_eye_drops", "Eye Drops", Items.HONEY_BOTTLE, "One drop in each eye. The bottle says they are for redness. It is the only thing here that is.", "Drink",
			"Heals 10% of your health, clears Blindness and Darkness and gives 25 more Speed and 40 more Intelligence for 30 seconds.", 40, player -> {
				Acts.heal(player, 0.1);
				player.removeEffect(MobEffects.BLINDNESS);
				player.removeEffect(MobEffects.DARKNESS);
				act.buff(player, "lookingin_eye_drops", 30, SPEED, 25, INTELLIGENCE, 40);
			}, "minecraft:glass_bottle", 1, "minecraft:kelp", 2);
		kit.odd("lookingin_wink", "Wink", Items.ENDER_EYE, "One eye with the lid half down. It has been caught in the middle of the thing it does.",
			Kit.click("Wink", 50, 30, "You step ten blocks the way you are facing. Everything within 24 blocks that was hunting you forgets you for five seconds.", player -> {
				if (!Acts.blink(player, 10)) {
					return;
				}
				List<Mob> hunters = new ArrayList<>(player.level().getEntitiesOfClass(Mob.class, new AABB(player.blockPosition()).inflate(24), mob -> mob.getTarget() == player));
				Tasks.Handle hold = Tasks.every(10, () -> hunters.forEach(mob -> {
					if (mob.isAlive() && mob.getTarget() == player) {
						mob.setTarget(null);
					}
				}));
				Tasks.later(100, hold::cancel);
				Sfx.circle(player.level(), player.position().add(0, 0.3, 0), 3, ParticleTypes.END_ROD, 24);
				Acts.sound(player, "block.iron_trapdoor.open", 1.2, 1.5);
			}));

		creatures(kit);
		site("lookingin_camp_above", "The Camp Seen From Above", 4, "lookingin_floater", "lookingin_floater", "lookingin_lashling");
		site("lookingin_duct", "The Tear", 3, "lookingin_lashling", "lookingin_stye", "lookingin_stye");
		site("lookingin_chart", "The Letter Card", 3, "lookingin_floater", "lookingin_lashling", "lookingin_floater");
		site("lookingin_glasses", "The Glasses", 3, "lookingin_stye", "lookingin_floater", "lookingin_stye");
		kit.loot("lookingin_camp_above", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("lookingin_salt_tablet", 1, 3, 0.6), Loot.rare("lookingin_dark_glasses", 0.02));
		kit.loot("lookingin_duct", Loot.drop("minecraft:glass_bottle", 2, 6, 0.7), Loot.drop("lookingin_eye_drops", 1, 2, 0.5), Loot.rare("lookingin_salt_cellar", 0.02));
		kit.loot("lookingin_chart", Loot.drop("minecraft:paper", 3, 9, 0.8), Loot.drop("lookingin_eye_drops", 1, 2, 0.5), Loot.rare("lookingin_dark_glasses", 0.02));
		kit.loot("lookingin_glasses", Loot.drop("minecraft:glass_pane", 3, 9, 0.7), Loot.drop("lookingin_salt_tablet", 1, 3, 0.6), Loot.rare("lookingin_dark_glasses", 0.03));
		// What lies at the end of a climb: on a lash, behind a lens, on top of a tear.
		kit.loot("lookingin_high", Loot.drop("lookingin_eye_drops", 2, 5, 1.0), Loot.drop("lookingin_salt_tablet", 3, 6, 0.9), Loot.drop("raw_lookingin_pupilblack", 2, 5, 0.8), Loot.drop("raw_lookingin_iriscopper", 2, 6, 0.8),
			Loot.rare("lookingin_dark_glasses", 0.06), Loot.rare("lookingin_salt_cellar", 0.06));
		kit.loot("lookingin_lid_room", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("lookingin_eye_drops", 2, 4, 0.8));
		kit.loot("lookingin_the_eye", Loot.drop("lookingin_wink", 1, 1, 1.0), Loot.drop("lookingin_salt_tablet", 2, 4, 0.8));
		kit.loot("lookingin_ring_hole", Loot.drop("minecraft:bone_meal", 3, 8, 0.7));
		kit.loot("lookingin_post", Loot.drop("lookingin_salt_tablet", 2, 4, 0.8), Loot.drop("lookingin_eye_drops", 1, 3, 0.7));
	}

	private void creatures(Kit kit) {
		floater = kit.creature(MobType.define("lookingin_floater", EntityTypes.ZOMBIE).name("Floater").hp(22).speed(0.9).every(20, mob -> {
			// It slides off to the side of whatever you look straight at, so you have to hit it without watching it.
			if (mob.getTarget() instanceof ServerPlayer player) {
				Vec3 to = mob.position().subtract(player.position()).normalize();
				if (to.dot(player.getLookAngle()) > 0.96 && mob.getRandom().nextInt(3) != 0) {
					Vec3 side = new Vec3(-to.z, 0, to.x).scale(mob.getRandom().nextBoolean() ? 1.1 : -1.1);
					mob.setDeltaMovement(side.x, 0.2, side.z);
					mob.needsSync = true;
				}
			}
		}), Look.suit("lookingin_floater").withHead());
		stye = kit.creature(MobType.define("lookingin_stye", EntityTypes.ZOMBIE).name("Stye").hp(30).speed(0.8).scale(1.1).every(80, mob -> {
			// It swells for two seconds and bursts. It is smaller afterwards and not much happier.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 144) {
				Vec3 at = mob.position();
				ServerLevel level = (ServerLevel) mob.level();
				Telegraph.circle(level, at, 4, 40, WET).onFire(() -> {
					if (!mob.isAlive()) {
						return;
					}
					for (ServerPlayer each : level.players()) {
						if (each.isAlive() && each.position().distanceTo(at) <= 4) {
							Damage.deal(each, mob, Hit.mob(Vitals.maxHp(each) * 0.1).knockback(0));
						}
					}
					Sfx.burst(level, at.add(0, 1, 0), ParticleTypes.SPLASH, 40, 0.5);
					mob.setHealth(Math.max(1f, mob.getHealth() * 0.6f));
				});
				Acts.sound(mob, "entity.generic.splash", 1.2, 0.6);
			}
		}), Look.suit("lookingin_stye").withHead());
		lashling = kit.creature(MobType.define("lookingin_lashling", EntityTypes.ZOMBIE).name("Lashling").hp(26).speed(1.0).every(50, mob -> {
			// It marks a line through you and a lash goes down the line. Step off it.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 16 && player.distanceToSqr(mob) < 324) {
				ServerLevel level = (ServerLevel) mob.level();
				Vec3 from = mob.position(), way = player.position().subtract(from).multiply(1, 0, 1).normalize();
				Vec3 to = from.add(way.scale(Math.min(player.position().distanceTo(from) + 6, 22)));
				Telegraph.line(level, from, to, 1.6, 30, DARK).onFire(() -> {
					for (ServerPlayer each : level.players()) {
						Vec3 along = each.position().subtract(from);
						double t = Math.clamp(along.dot(way), 0, from.distanceTo(to));
						if (each.isAlive() && each.position().distanceTo(from.add(way.scale(t))) <= 1.5) {
							Damage.deal(each, mob, Hit.mob(Vitals.maxHp(each) * 0.07).knockback(0));
						}
					}
				});
				Acts.sound(mob, "entity.sheep.shear", 1.2, 0.7);
			}
		}), Look.suit("lookingin_lashling").withHead());
		lookout = kit.creature(MobType.define("lookingin_lookout", EntityTypes.VINDICATOR).name("Lookout").hp(46).speed(1.5).scale(1.1).every(4, mob -> {
			// It does not move while anybody is looking straight at it. Look away and it is nearer.
			if (!(mob.level() instanceof ServerLevel level)) {
				return;
			}
			boolean seen = false;
			for (ServerPlayer each : level.players()) {
				if (each.isSpectator() || each.distanceToSqr(mob) > 2304) {
					continue;
				}
				Vec3 to = mob.getEyePosition().subtract(each.getEyePosition()).normalize();
				if (to.dot(each.getLookAngle()) > 0.9 && each.hasLineOfSight(mob)) {
					seen = true;
					break;
				}
			}
			mob.setNoAi(seen);
		}), Look.suit("lookingin_lookout").withHead());
		local(floater, 6);
		local(lashling, 5);
		local(stye, 3);
		hunter(lookout);
		body = kit.creature(CopyBoss.body("lookingin_blink", "The Blink", EntityTypes.ZOMBIE, 2.8), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new TheBlink(this, level, centre, participants);
	}

	/**
	 * The Blink: the lid of the eye, living round the doorway. It lifts and slams shut over the room, and while it is shut nothing hurts it
	 * and everybody is blinded and carried somewhere else. When it opens the eye is raw for four seconds and takes more. Between blinks
	 * it stares, rolls tears across the floor, grows lashes and in the second half calls every river in.
	 */
	private static final class TheBlink extends CopyBoss {
		private boolean shut;
		private long raw;
		private Body lid;

		TheBlink(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("lookingin_dark_glasses", 0.06), rare("lookingin_salt_cellar", 0.06));
			basicAttack(pct(8), 1.6);
			move(blink(), 1.6, 18);
			move(circles("Lash", DARK, 3.2, 12, Blk.of("cc:lookingin_lash"), target -> {
				List<Vec3> spots = round(target.position(), 5, 4.5, boss().getRandom().nextDouble() * 6);
				spots.add(target.position());
				return spots;
			}), 1.5, 9);
			move(lanes("Lid Line", SKIN, 2.4, 14, target -> {
				Vec3 from = boss().position(), way = com.civilcraft.slayer.Kit.flat(target.position().subtract(from)), across = new Vec3(-way.z, 0, way.x).scale(4);
				return List.of(from.add(across), from.add(across).add(way.scale(30)), from.subtract(across), from.subtract(across).add(way.scale(30)));
			}), 1.4, 8);
			move(tears(), 1.6, 12);
			move(stare(), 2.0, 14);
			move(riversIn().fromPhase(2), 1.8, 18);
			phase(0.6, () -> {
				say("&7It has stopped waiting for you to be ready.");
				call(floater, 2, 9);
			});
			phase(0.3, () -> {
				say("&7Something red has swelled on the lid.");
				call(stye, 2, 9);
			});
		}

		/** Shut it hurts for nothing. Open it is raw for four seconds and takes half again. */
		@Override
		protected double damageTakenScale() {
			return shut ? 0 : Tasks.tick() < raw ? 1.5 : 1;
		}

		private Vec3 arena(double radius) {
			double a = boss().getRandom().nextDouble() * Math.PI * 2;
			return new Vec3(centre().x + Math.cos(a) * radius, centre().y, centre().z + Math.sin(a) * radius);
		}

		/** The lid lifts, hangs, and comes down. People are carried off blind and dark rings mark where lashes will stand when it opens. */
		private Move blink() {
			return Move.of("Blink", (fight, target, windup) -> {
				say("&7The lid lifts.");
				Acts.sound(boss(), "block.iron_trapdoor.open", 3, 0.5);
				fight.after(windup, () -> close(phase() >= 3 ? 50 : 70));
			});
		}

		private void close(int ticks) {
			shut = true;
			Acts.sound(boss(), "block.iron_trapdoor.close", 3, 0.5);
			BlockState skin = Blk.of("pink_terracotta"), black = Blk.of("black_concrete");
			lid = Body.on(boss()).block(skin, 0, 2.6, 2.7, 5.4f, 5.6f, 0.9f).block(black, 0, 2.6, 3.2, 5.4f, 0.14f, 0.2f);
			for (int i = -3; i <= 3; i++) {
				lid.block(black, i * 0.75, 2.2, 3.25, 0.16f, 0.9f, 0.16f);
			}
			lid.start();
			List<ServerPlayer> people = present();
			List<Vec3> marks = new ArrayList<>();
			for (int i = 0; i < 3 + people.size(); i++) {
				marks.add(arena(8 + boss().getRandom().nextDouble() * 14));
			}
			for (ServerPlayer each : people) {
				Acts.effect(each, MobEffects.BLINDNESS, (ticks - 20) / 20.0, 1);
				Vec3 to = arena(6 + boss().getRandom().nextDouble() * 16);
				each.teleportTo(level(), to.x, to.y, to.z, Set.of(), each.getYRot() + 90 + boss().getRandom().nextFloat() * 180, each.getXRot(), true);
			}
			for (Vec3 at : marks) {
				Telegraph mark = Telegraph.circle(level(), at, 3.5, ticks, DARK);
				mark(mark, () -> hit(mark, pct(20), 0.7, at));
			}
			after(ticks, this::open);
		}

		private void open() {
			shut = false;
			raw = Tasks.tick() + 80;
			if (lid != null) {
				lid.stop();
				lid = null;
			}
			Acts.sound(boss(), "block.iron_trapdoor.open", 3, 0.7);
			say("&7The eye is open and raw.");
			Sfx.burst(level(), boss().position().add(0, 3, 0), ParticleTypes.CLOUD, 30, 0.4);
		}

		/** One ring under somebody and then a second one wherever they ran to. */
		private Move stare() {
			return Move.of("Stare", (fight, target, windup) -> {
				Vec3 at = target.position();
				Telegraph first = Telegraph.circle(level(), at, 5.5, windup, PALE);
				fight.mark(first, () -> {
					fight.hit(first, pct(22), 0.7, at);
					if (target.isAlive()) {
						Vec3 then = target.position();
						Telegraph second = Telegraph.circle(level(), then, 5.5, 26, PALE);
						fight.mark(second, () -> fight.hit(second, pct(22), 0.7, then));
					}
				});
			});
		}

		/** Six wide lanes light across the floor one after another and a tear runs down each. Go in after one has gone. */
		private Move tears() {
			return Move.of("Tear Rolls", (fight, target, windup) -> {
				Vec3 c = boss().position();
				double a = boss().getRandom().nextDouble() * Math.PI;
				Vec3 dir = new Vec3(Math.cos(a), 0, Math.sin(a)), side = new Vec3(-dir.z, 0, dir.x);
				for (int i = 0; i < 6; i++) {
					double off = (i - 2.5) * 5.5;
					Vec3 from = c.add(side.scale(off)).subtract(dir.scale(26)), to = c.add(side.scale(off)).add(dir.scale(26));
					Telegraph mark = Telegraph.line(level(), from, to, 2.6, windup + i * 10, TEAR);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(15), 0.6, from);
						Acts.sound(boss(), "block.pointed_dripstone.drip_water", 2, 0.6);
					});
				}
			});
		}

		/** A red ring marks the edge of the pull. Then every river in the room runs in and everyone is hauled to the lid. */
		private Move riversIn() {
			return Move.of("Rivers In", (fight, target, windup) -> {
				Vec3 at = boss().position();
				say("&7Every river in the room turns toward the lid.");
				Telegraph warn = Telegraph.ring(level(), at, 7.5, 30, windup, WET);
				fight.mark(warn, () -> {
					for (ServerPlayer each : present()) {
						Vec3 way = at.subtract(each.position());
						if (way.lengthSqr() > 1) {
							Vec3 pull = way.normalize().scale(1.5);
							each.setDeltaMovement(pull.x, 0.35, pull.z);
							each.connection.send(new net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket(each));
						}
					}
					Telegraph slam = Telegraph.circle(level(), at, 7.5, 26, WET);
					fight.mark(slam, () -> fight.hit(slam, pct(24), 0.9, at));
				});
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState white = Blk.of("white_concrete"), skin = Blk.of("pink_terracotta"), brown = Blk.of("brown_concrete"), green = Blk.of("green_concrete"),
				lime = Blk.of("lime_concrete"), black = Blk.of("black_concrete"), red = Blk.of("red_concrete");
			Body eye = Body.on(boss());
			eye.block(white, 0, 2.6, 0, 4.6f, 4.6f, 4.6f).block(brown, 0, 2.6, 2.3, 2.8f, 2.8f, 0.2f).block(green, 0, 2.6, 2.38, 2.2f, 2.2f, 0.2f)
				.block(lime, 0, 2.6, 2.44, 1.5f, 1.5f, 0.2f).block(black, 0, 2.6, 2.5, 0.9f, 0.9f, 0.2f)
				.block(red, 1.5, 3.1, 2.31, 1.1f, 0.12f, 0.1f).block(red, -1.5, 2.0, 2.31, 0.12f, 1.2f, 0.1f)
				.block(skin, 0, 5.2, 0.1, 5.0f, 0.9f, 5.0f).block(skin, 0, 0.2, 0.1, 5.0f, 0.6f, 5.0f);
			for (int i = -2; i <= 2; i++) {
				eye.block(black, i * 0.9, 5.9, 2.5, 0.16f, 1.1f, 0.16f).block(black, i * 0.9, -0.3, 2.5, 0.16f, 1.0f, 0.16f);
			}
			eye.start();
			onCleanup(() -> {
				eye.stop();
				if (lid != null) {
					lid.stop();
				}
			});
		}
	}
}
