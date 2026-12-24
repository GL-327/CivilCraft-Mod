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
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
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
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;

/**
 * Copy A10, Please Hold. Subject: one telephone, left on hold. Open ground the colour of waiting rooms with no rooms on it: stepped
 * mounds of eight bars that look the same from every side, a plain of painted bays, waveform hills and cord country where coils of
 * black cable lie over the hills. One queue crosses all of it in a worn lane with a stanchion post at every seventh step, and nobody
 * is in it. Anyone who stands still long enough goes on hold, and whatever was after them waits too.
 */
public final class PleaseHold extends Copy {
	private static final String[] PARTS = {"eight_bars", "the_queue", "hold_music", "curly_cord"};
	private static final int TAPE = 0xE0C640;
	private static final int GREEN = 0x9CF0C8;
	private static final int CREAM = 0xE8DFC4;
	private static final int DEEP = 0x6A655E;
	/** Seconds of standing still before a person is on hold. */
	private static final int HOLD = 160;
	/** Per person: block x2, block z2, tick they stopped, tick last looked at, announced, tick last mended. */
	private static final Map<UUID, long[]> STILL = new HashMap<>();
	private static final Map<UUID, Integer> NUMBER = new HashMap<>();
	private static final Map<LivingEntity, long[]> BARS = new HashMap<>();
	private static MobType figure;
	private static MobType ringer;
	private static MobType body;

	public PleaseHold() {
		super(Letter.A, 10, "Please Hold", 0xE8DFC4);
	}

	@Override
	public String subject() {
		return "one telephone, left on hold";
	}

	@Override
	public String subjectPlace() {
		return "holdline_subject";
	}

	@Override
	public String thinPointPlace() {
		return "holdline_thin_point";
	}

	@Override
	public String postPlace() {
		return "holdline_post";
	}

	/** How long somebody has stood still, in ticks. Cheap to ask twice in one tick. */
	private static long stillTicks(ServerPlayer player) {
		return Tasks.tick() - still(player)[2];
	}

	private static long[] still(ServerPlayer player) {
		long now = Tasks.tick();
		long[] s = STILL.computeIfAbsent(player.getUUID(), key -> new long[] {1L << 40, 1L << 40, now, -1, 0, 0});
		if (s[3] != now) {
			long bx = Math.round(player.getX() * 2), bz = Math.round(player.getZ() * 2);
			if (Math.abs(bx - s[0]) > 1 || Math.abs(bz - s[1]) > 1) {
				s[0] = bx;
				s[1] = bz;
				s[2] = now;
				s[4] = 0;
			}
			s[3] = now;
		}
		return s;
	}

	@Override
	public String arrival() {
		return "Reading: eight bars. Somebody has put you on hold.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:waiting_tile", "cc:hold_felt", "cc:handset_plastic");
	}

	@Override
	public String bossPlace() {
		return "holdline_dial";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Line(seed);
	}

	/**
	 * Standing still puts you on hold. After eight seconds whatever is after you within twenty blocks loses you and waits where it
	 * is, and you mend a little. Moving takes you off again. Three small things happen now and then that nobody explains: a click
	 * behind you, a number that is always nearly the front and a line of footprints that walk off up the lane ahead of you.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		if (player.isSpectator()) {
			return;
		}
		long[] s = still(player);
		if (Tasks.tick() - s[2] >= HOLD) {
			if (s[4] == 0) {
				s[4] = 1;
				Acts.sound(player, "block.note_block.chime", 1.0, 1.2);
				player.sendSystemMessage(Txt.of("&7Your call is important to us. Please hold."));
			}
			for (LivingEntity each : Gear.nearby(level, player.position(), 20, e -> e instanceof Mob m && m.getTarget() == player)) {
				Mob mob = (Mob) each;
				mob.setTarget(null);
				mob.getNavigation().stop();
			}
			Acts.heal(player, 0.01);
		}
		if (level.getRandom().nextInt(600) == 0) {
			Vec3 back = com.civilcraft.slayer.Kit.flat(player.getLookAngle()).scale(-3);
			Acts.sound(level, player.position().add(back), "block.lever.click", 1.0, 0.6);
		}
		if (Acts.every(player, "holdline_number", 480)) {
			int n = NUMBER.merge(player.getUUID(), 7, (old, first) -> old <= 2 ? 8 : old - 1);
			player.sendSystemMessage(Txt.of("&7You are number " + n + " in the queue."));
		}
		double[] way = Line.dirOf(level.getSeed());
		if (Math.abs(Line.offset(level.getSeed(), way[0], way[1], player.getX(), player.getZ())) < 3.2 && Acts.every(player, "holdline_ahead", 200)) {
			Vec3 look = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
			double sign = look.x * way[0] + look.z * way[1] >= 0 ? 1 : -1;
			Vec3 from = player.position();
			for (int i = 1; i <= 10; i++) {
				int n = i;
				Tasks.later(i * 8, () -> {
					double x = from.x + way[0] * sign * (3 + 2 * n), z = from.z + way[1] * sign * (3 + 2 * n);
					double y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(x), (int) Math.floor(z));
					Sfx.burst(level, new Vec3(x, y + 0.1, z), ParticleTypes.POOF, 1, 0.01);
					Acts.sound(level, new Vec3(x, y, z), "block.wool.step", 0.5, 0.9);
				});
			}
		}
	}

	private static boolean inside(ServerPlayer player) {
		return Copies.of(player.level()) instanceof PleaseHold;
	}

	/**
	 * Four kinds of ground in cells about 240 blocks across. Bars are mounds of eight steps ringed the same from every side. The
	 * queue is a plain of painted bays. Music rolls in long waveforms that swell and fall. Cord country is hills with ridges of
	 * black cable laid across them. A lane about six blocks wide runs through all four, worn smooth, with a gorge cut for it through
	 * anything that is in the way.
	 */
	private static final class Line extends Land {
		private static final int BASE = 82;
		private static final double HALF = 3.2;
		private final double ux, uz;
		private final BlockState tile = b("cc:waiting_tile"), felt = b("cc:hold_felt"), plastic = b("cc:handset_plastic"), tape = b("cc:queue_line"), bed = b("bedrock"),
			cord = b("black_concrete"), iron = b("iron_block"), yellow = b("yellow_concrete"), lamp = b("redstone_lamp[lit=true]"), light = b("light_gray_concrete"),
			dark = b("gray_concrete"), white = b("white_concrete"), bench = b("spruce_slab[type=top]"), bars = b("iron_bars"), note = b("note_block"), cauldron = b("cauldron"),
			rod = b("lightning_rod");

		static double[] dirOf(long seed) {
			double a = Noise.unit(Noise.hash(seed, 10, 1)) * Math.PI * 2;
			return new double[] {Math.cos(a), Math.sin(a)};
		}

		/** Signed distance across to the nearest lane. They repeat every 1300 blocks and wander. */
		static double offset(long seed, double ux, double uz, double x, double z) {
			double u = x * ux + z * uz, v = -x * uz + z * ux;
			double w = v - 70 * Math.sin(u / 280.0 + 1.3) - 30 * Noise.at(seed ^ 41, x, z, 210);
			return w - 1300.0 * Math.floor((w + 650.0) / 1300.0);
		}

		Line(long seed) {
			super(seed);
			double[] d = dirOf(seed);
			ux = d[0];
			uz = d[1];
		}

		private final class Here {
			int kind;
			double blend;
			double h;
			int tier = -1;
			double tierPos;
			double wave;
			boolean cordRidge;
			double laneW;
			double laneT;
			double u;

			Here(int x, int z) {
				Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 240);
				kind = (int) (cell.roll(1) * 4);
				blend = Noise.step(2, 46, cell.edge());
				u = x * ux + z * uz;
				double base = BASE + 6 * Noise.layers(seed ^ 2, x, z, 320, 3);
				double own;
				switch (kind) {
					case 0 -> {
						double r = 46 + cell.roll(2) * 30;
						double t = 1 - (cell.distance() + 5 * Noise.at(seed ^ 3, x, z, 40)) / r;
						if (t > 0) {
							double s = Math.min(t, 0.999) * 8;
							tier = (int) s;
							tierPos = s - tier;
							own = base + 5 * tier + 5 * Noise.step(0, 0.6, tierPos);
						} else {
							own = base + 1;
						}
					}
					case 1 -> own = base - 2 + 1.5 * Noise.layers(seed ^ 5, x, z, 60, 2);
					case 2 -> {
						double v = -x * uz + z * ux;
						double env = 0.5 + 0.5 * Math.sin(v / 170.0 + 2.0 * Noise.at(seed ^ 8, x, z, 260));
						wave = Math.sin(u / 11.0 + 2.2 * Math.sin(u / 61.0));
						own = base + 12 + (4 + 30 * env) * (0.5 + 0.5 * wave);
					}
					default -> {
						own = base + 8 + 22 * Math.pow(0.5 + 0.5 * Noise.layers(seed ^ 21, x, z, 110, 3), 1.2);
						if (Noise.ridge(seed ^ 23, x, z, 60) > 0.93) {
							cordRidge = true;
							own += 2;
						}
					}
				}
				h = Noise.mix(base, own, blend);
				laneW = offset(seed, ux, uz, x, z);
				laneT = 1 - Noise.step(HALF, HALF + 5, Math.abs(laneW));
				if (laneT > 0) {
					h = Noise.mix(h, BASE + 4 + 3 * Noise.layers(seed ^ 42, x, z, 400, 2), laneT);
				}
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
			return (int) (Noise.cell(seed ^ 1, x, z, 240).roll(1) * 4);
		}

		@Override
		public void column(Column c) {
			Here h = new Here(c.x, c.z);
			int top = h.top();
			c.set(c.minY, bed);
			c.fill(c.minY + 1, top, felt);
			for (int y = c.minY + 2; y < top - 3; y++) {
				if (Math.floorMod(y * 2 + (int) (c.x * 0.15 + c.z * 0.1), 23) < 3) {
					c.set(y, plastic);
				}
			}
			// Conduit: runs of tunnel where two slow fields cross zero.
			for (int y = -52; y < top - 8; y += 4) {
				double a = Noise.at(seed ^ 31, c.x, y, c.z, 38), b = Noise.at(seed ^ 32, c.x, y, c.z, 38);
				if (Math.abs(a) < 0.06 && Math.abs(b) < 0.06) {
					c.fill(y, y + 3, b("air"));
				}
			}
			switch (h.kind) {
				case 0 -> {
					c.fill(top - 2, top, tile);
					if (h.tier >= 0 && h.tierPos < 0.6) {
						c.set(top, plastic);
					}
				}
				case 1 -> {
					c.fill(top - 2, top, tile);
					if (Math.floorMod(c.x, 24) == 0 || Math.floorMod(c.z, 24) == 0) {
						c.set(top, tape);
					}
				}
				case 2 -> {
					c.fill(top - 2, top, felt);
					c.set(top, h.wave > 0.9 ? plastic : h.wave < -0.9 ? tile : felt);
				}
				default -> {
					c.fill(top - 2, top, felt);
					c.set(top, h.cordRidge ? cord : Noise.at(seed ^ 24, c.x, c.z, 7) > 0.35 ? tile : felt);
				}
			}
			if (h.laneT > 0.5) {
				double aw = Math.abs(h.laneW);
				c.fill(top - 2, top, tile);
				c.set(top, aw > 2.4 && aw < 3.2 || aw < 0.5 && Math.floorMod((int) Math.floor(h.u), 6) < 3 ? tape : tile);
			}
		}

		private void bench(Dresser d, int x, int y, int z, double dx, double dz) {
			for (int i = -2; i <= 2; i++) {
				int px = (int) Math.round(x + dx * i), pz = (int) Math.round(z + dz * i);
				d.set(px, y + 1, pz, bench);
				if (Math.abs(i) == 2) {
					d.set(px, y, pz, iron);
				}
			}
		}

		private void kiosk(Dresser d, int x, int y, int z) {
			d.post(x, y, z, 2, iron);
			d.set(x, y + 2, z, cord);
			d.set(x, y + 3, z, lamp);
		}

		/** A coil of cable lying on its side, four turns, with the lowest part of each turn buried. */
		private void coil(Dresser d, int x, int y, int z, double ang) {
			double dx = Math.cos(ang), dz = Math.sin(ang), px = -dz, pz = dx, r = d.range(2.4, 3.4);
			double lx = 0, ly = 0, lz = 0;
			for (int i = 0; i <= 40; i++) {
				double a = i * Math.PI / 5, t = i * 0.26;
				double nx = x + dx * t + px * Math.cos(a) * r, nz = z + dz * t + pz * Math.cos(a) * r, ny = y + r - 0.5 + Math.sin(a) * r;
				if (i > 0) {
					d.beam(lx, ly, lz, nx, ny, nz, 0.9, 0.9, cord);
				}
				lx = nx;
				ly = ny;
				lz = nz;
			}
		}

		@Override
		public void dress(Dresser d) {
			// The queue itself: a post at every seventh step along both edges of the lane, a bench and a ticket kiosk now and then.
			for (int x = d.x0; x < d.x0 + 16; x++) {
				for (int z = d.z0; z < d.z0 + 16; z++) {
					double aw = Math.abs(offset(seed, ux, uz, x, z));
					if (aw < 3.0 || aw >= 6.2) {
						continue;
					}
					long step = (long) Math.floor(x * ux + z * uz);
					int y = d.top(x, z) + 1;
					if (aw < 4.1 && Math.floorMod(step, 7) == 0) {
						d.post(x, y, z, 2, iron);
						d.set(x, y + 2, z, yellow);
					} else if (aw >= 5.0 && Math.floorMod(step, 43) == 0) {
						d.whole(x, y, z, (px, py, pz) -> kiosk(d, px, py, pz));
					} else if (aw >= 5.0 && Math.floorMod(step, 43) == 21) {
						d.whole(x, y, z, (px, py, pz) -> bench(d, px, py, pz, ux, uz));
					}
				}
			}
			// Bars: the signal glyph, eight columns rising, the last two dark. And masts.
			d.scatter(0.14, 0, (x, y, z) -> {
				for (int i = 0; i < 8; i++) {
					int top = 2 + i * 2;
					for (int dx = 0; dx < 2; dx++) {
						d.post(x + i * 2 + dx, y - 1, z, top, i < 6 ? white : dark);
						d.post(x + i * 2 + dx, y - 1, z + 1, top, i < 6 ? white : dark);
					}
					d.set(x + i * 2, y - 1 + top, z, i < 6 ? lamp : dark);
				}
			});
			d.scatter(0.2, 0, (x, y, z) -> {
				int h = d.range(18, 34);
				d.post(x, y - 1, z, h, iron);
				d.post(x, y - 1 + h, z, 3, rod);
				d.set(x + 1, y + h - 3, z, lamp);
			});
			// The queue plain: benches in no order, kiosks, bins.
			d.scatter(0.5, 1, (x, y, z) -> {
				double a = d.range(0.0, Math.PI);
				bench(d, x, y, z, Math.cos(a), Math.sin(a));
			});
			d.scatter(0.2, 1, (x, y, z) -> kiosk(d, x, y, z));
			d.scatter(0.5, 1, (x, y, z) -> d.set(x, y, z, cauldron));
			d.scatter(0.1, 1, (x, y, z) -> {
				d.post(x, y, z, 7, iron);
				d.post(x + 4, y, z, 7, iron);
				d.post(x + 1, y + 5, z, 3, cord);
				d.post(x + 2, y + 5, z, 3, cord);
				d.post(x + 3, y + 5, z, 3, cord);
				d.set(x + 2, y + 6, z, lamp);
			});
			// Hold music: speaker poles with a horn on top, set to play when somebody leans on them.
			d.scatter(0.3, 2, (x, y, z) -> {
				int h = d.range(10, 22);
				d.post(x, y - 1, z, h, iron);
				d.blob(x, y + h, z, 2.6, 1.1, 2.6, 0.2, false, light);
				d.blob(x, y + h + 1, z, 1.4, 0.7, 1.4, 0.0, false, dark);
				d.set(x, y + h + 2, z, note);
			});
			// Cord country: coils, and plugs left standing in the ground with nothing on the end.
			d.scatter(0.14, 3, (x, y, z) -> coil(d, x, y, z, d.range(0.0, Math.PI * 2)));
			d.scatter(0.4, 3, (x, y, z) -> {
				d.post(x, y, z, 4, bars);
				d.set(x, y + 4, z, yellow);
			});
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		kit.block("waiting_tile", "Waiting Tile", 0.9, 0, "Paving laid for people to stand on. It is worn smooth in a shallow dip and there is nobody to have worn it.");
		kit.block("hold_felt", "Hold Felt", 1.1, 0, "Grey and tightly woven. It takes the sound out of a place and keeps it.");
		kit.block("handset_plastic", "Handset Plastic", 1.3, 0, "Cream coloured and a little yellow where a thumb would go. It is warm.");
		kit.block("queue_line", "Queue Line", 0.8, 0, "Tape the width of a boot. Everything here is arranged to be behind it.");
		kit.ore("carbon_grain", "Carbon Grain", 0, -20, 150, 0, Items.COAL, "The black grit that sat behind a microphone and turned voices into current. Some of it still hisses.");
		kit.ore("pair_copper", "Pair Copper", 1, -40, 130, 0, Items.COPPER_INGOT, "Two wires twisted so they would not hear each other. They hear each other.");
		kit.ore("bakelite", "Bakelite", 2, -64, 60, 0, Items.BRICK, "Brown and glossy. It was the first plastic and it has not forgiven anyone.");
		kit.ore("dial_tone", "Dial Tone", 3, -64, 10, 4, Items.AMETHYST_SHARD, "A green that hums. It is the sound that means you may go ahead, held still.");
		kit.part("coiled_cord", "Cord of the Agent", Items.LEAD, "A curly cord that has been stretched across the room so many times it has stopped springing back.");

		kit.armour("holdline", "Holdline", new String[] {"Holdline Headset", "Cord Cuirass", "Booth Greaves", "Long-Distance Boots"}, CREAM, 1.0,
				"Cream plastic with a dial on the breast and a long black cord let out behind. It is very patient.", DEFENSE, 30, INTELLIGENCE, 20)
			.two("Queued. +40 Defense and +25 Health.", DEFENSE, 40, HEALTH, 25)
			.four("Please Hold: stand still for three seconds and you are on hold. Until you move you mend 3% of your health every second and have 150 more Defense. +30 Health.", HEALTH, 30)
			.always(player -> {
				if (stillTicks(player) >= 60) {
					act.buff(player, "holdline_hold", 1.5, DEFENSE, 150);
					long now = Tasks.tick();
					long[] s = still(player);
					if (now - s[5] >= 20) {
						s[5] = now;
						Acts.heal(player, 0.03);
					}
				}
			})
			.on(1, Kit.onHurt("Please Hold", 8, "With the whole set worn, whatever hits you is put on hold: slowed to a crawl for three seconds. Once every eight seconds.", (player, attacker) -> {
				if (Gear.setForm(player, "holdline") <= 0) {
					return;
				}
				Acts.effect(attacker, MobEffects.SLOWNESS, 3, 4);
				Acts.sound(player, "block.note_block.bit", 1.0, 0.6);
			})).winged().make();

		kit.gear("dial_blade", "Dial Blade", ItemKind.SWORD, true, "A rotary dial with a blade coming out of the hub. The finger stop is real and it will take your finger.",
			List.of(Kit.click("Dial Round", 60, 9, "Spins the dial: eight lanes 12 blocks long go out from you one after another, a quarter second apart, the first where you look. Each cuts what it crosses for 210.", player -> {
				ServerLevel level = player.level();
				Vec3 look = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				for (int i = 0; i < 8; i++) {
					int n = i;
					double a = Math.PI / 4 * i;
					Vec3 way = new Vec3(look.x * Math.cos(a) - look.z * Math.sin(a), 0, look.x * Math.sin(a) + look.z * Math.cos(a));
					Tasks.later(i * 5, () -> {
						Vec3 eye = player.getEyePosition().add(0, -0.4, 0), end = eye.add(way.scale(12));
						Gear.along(player, eye, end, 1.4).forEach(each -> act.strike(player, each, 210));
						Beam.fire(level, eye, end, new Beam.Options(CREAM, 0.12f, 6, false));
						Acts.sound(level, eye, "block.note_block.chime", 1.0, 0.8 + n * 0.1);
					});
				}
			})), DAMAGE, 200, STRENGTH, 85, CRIT_DAMAGE, 50, INTELLIGENCE, 30);
		kit.gear("patch_lance", "Patch Lance", ItemKind.SPEAR, false, "A patch cable, stood on end. It will put you through to whatever it is pointed at.",
			List.of(Kit.onHit("Patch Through", 4, "The jack goes into the target and another socket nearby. It jumps up to three times between enemies within eight blocks and cuts each for 170.", (player, target) -> {
				act.chain(player, target, GREEN, 3, 8, 170);
				Acts.sound(player, "block.note_block.pling", 1.0, 1.4);
			})), DAMAGE, 180, STRENGTH, 85, SPEED, 10);
		kit.gear("antenna_bow", "Antenna Bow", ItemKind.BOW, false, "A radio aerial bent into a bow. It gets better reception the more it is used.",
			List.of(Kit.onHit("Full Signal", 0, "Each arrow that finds the same target within five seconds of the last puts up another bar. At eight bars the signal is full and everything within four blocks of the target is cut for 380.", (player, target) -> {
				long now = Tasks.tick();
				BARS.values().removeIf(v -> v[1] < now);
				long[] bars = BARS.computeIfAbsent(target, key -> new long[2]);
				bars[0]++;
				bars[1] = now + 100;
				Acts.sound(player, "block.note_block.pling", 1.0, 0.7 + bars[0] * 0.09);
				Sfx.burst(player.level(), target.getEyePosition(), ParticleTypes.NOTE, (int) bars[0], 0.3);
				if (bars[0] >= 8) {
					BARS.remove(target);
					Gear.nearby(player.level(), target.position(), 4, Gear.enemies(player)).forEach(each -> act.strike(player, each, 380));
					Sfx.circle(player.level(), target.position().add(0, 0.3, 0), 4, ParticleTypes.END_ROD, 40);
				}
			})), DAMAGE, 172, STRENGTH, 75, CRIT_CHANCE, 12);
		kit.gear("handset_club", "Handset Club", ItemKind.MACE, false, "The handset, held by the middle. Somebody was hung up on with this.",
			List.of(Kit.click("Hang Up", 55, 8, "Slams the ground five blocks round for 240. Everything caught is thrown up and cannot move for two seconds when it lands.", player -> {
				Vec3 at = player.position().add(com.civilcraft.slayer.Kit.flat(player.getLookAngle()).scale(2.5));
				ServerLevel level = player.level();
				act.blast(player, at, CREAM, 5, 10, 240, hit -> {
					hit.forEach(each -> {
						if (!Gear.resistsControl(each)) {
							each.setDeltaMovement(0, 0.9, 0);
							each.needsSync = true;
						}
						Acts.effect(each, MobEffects.SLOWNESS, 2, 6);
					});
					Sfx.burst(level, at, ParticleTypes.CLOUD, 24, 0.3);
					Acts.sound(level, at, "block.lever.click", 1.5, 0.5);
				});
			})), DAMAGE, 240, STRENGTH, 100, DEFENSE, 25);
		kit.gear("operator_staff", "Operator's Staff", ItemKind.STAFF, false, "A headset on a pole. It is always listening for the one word and the word is never said.",
			List.of(Kit.click("Transfer", 70, 12, "Picks a spot where you look, up to 28 blocks off. Everything within eight blocks of it is dragged there and, a moment later, cut for 260 and slowed to a crawl for three seconds.", player -> {
				ServerLevel level = player.level();
				Vec3 at = Acts.aim(player, 28);
				for (int i = 0; i < 4; i++) {
					Tasks.later(i * 3, () -> Acts.pull(player, at, 8, 1.1));
				}
				act.blast(player, at, TAPE, 5, 14, 260, hit -> hit.forEach(each -> Acts.effect(each, MobEffects.SLOWNESS, 3, 4)));
				Sfx.circle(level, at.add(0, 0.3, 0), 8, ParticleTypes.NOTE, 40);
				Acts.sound(player, "block.note_block.bell", 1.2, 0.8);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "payphone_pick", "Payphone Pick", "Made from a coin box, the part that only ever took.",
			Kit.click("Trace the Call", 30, 20, "Finds the nearest ore of this world within sixteen blocks and draws a line of notes to it for three seconds.", player -> {
				ServerLevel level = player.level();
				Set<net.minecraft.world.level.block.Block> ores = new HashSet<>();
				ores().forEach(ore -> ores.add(Blk.of("cc:" + ore.blockId()).getBlock()));
				BlockPos mid = player.blockPosition();
				BlockPos best = null;
				double bestD = Double.MAX_VALUE;
				for (BlockPos each : BlockPos.betweenClosed(mid.offset(-16, -16, -16), mid.offset(16, 16, 16))) {
					if (ores.contains(level.getBlockState(each).getBlock()) && each.distSqr(mid) < bestD) {
						bestD = each.distSqr(mid);
						best = each.immutable();
					}
				}
				if (best == null) {
					player.sendSystemMessage(Txt.of("&7The line is busy."));
					return;
				}
				Vec3 from = player.getEyePosition().add(0, -0.3, 0), to = Vec3.atCenterOf(best);
				for (int i = 0; i < 6; i++) {
					Tasks.later(i * 10, () -> Sfx.line(level, from, to, ParticleTypes.NOTE, 1.2));
				}
				Acts.sound(player, "block.note_block.bell", 1.0, 0.6 + (float) Math.min(1.0, 8 / Math.sqrt(Math.max(1, bestD))));
			}));
		kit.tool(ItemKind.TOOL_AXE, "cord_axe", "Cord Axe", "Cuts a coiled cord so it stays cut.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "coin_scoop", "Coin Scoop", "For the return slot. Nothing comes out of it but it has had practice.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "cable_reaper", "Cable Reaper", "Cuts a swathe of the black cord that grows wild here.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "holdline_rod", "Line Rod", "A telephone line with a hook on it. Whatever bites says hello first.", null, INTELLIGENCE, 20);

		kit.charm("hold_wristband", "Hold Wristband", Items.LEAD, "Issued at the front of the line. It is snug and nobody remembers putting it on.",
			"Once you have stood still for a second you have 90 more Defense until you move.", player -> {
				if (stillTicks(player) >= 20) {
					act.buff(player, "hold_wristband", 1.5, DEFENSE, 90);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("priority_ticket", "Priority Ticket", Items.PAPER, "Number 1. It has never been called and it has never been wrong.",
			"On the queue's own lane you are 40 faster and have 60 more Defense, as everyone ahead of you has left.", player -> {
				if (inside(player)) {
					double[] way = Line.dirOf(player.level().getSeed());
					if (Math.abs(Line.offset(player.level().getSeed(), way[0], way[1], player.getX(), player.getZ())) < 3.4) {
						act.buff(player, "priority_ticket", 1.5, SPEED, 40, DEFENSE, 60);
					}
				}
			}, STRENGTH, 15, SPEED, 10);
		kit.food("machine_biscuit", "Machine Biscuit", Items.COOKIE, "From the machine that took your coin and gave you this and then, a little later, your coin back.", "Eat",
			"Heals 25% of your health and gives 40 more Speed for 20 seconds.", 25, player -> {
				Acts.heal(player, 0.25);
				act.buff(player, "machine_biscuit", 20, SPEED, 40);
			}, "minecraft:wheat", 2, "minecraft:sugar", 1);
		kit.food("paper_cup_tea", "Paper Cup of Tea", Items.HONEY_BOTTLE, "Poured at ten past eight and lukewarm ever since. It is exactly as good as it was.", "Drink",
			"Heals 10% of your health and gives 60 more Defense and 30 more Intelligence for 30 seconds.", 40, player -> {
				Acts.heal(player, 0.1);
				act.buff(player, "paper_cup_tea", 30, DEFENSE, 60, INTELLIGENCE, 30);
			}, "minecraft:glass_bottle", 1, "minecraft:sweet_berries", 2);
		kit.odd("take_a_number", "Take a Number", Items.PAPER, "Red, tired and warm. It gives out one ticket and then thinks about it.",
			Kit.click("Take a Number", 40, 45, "Gives every enemy within 20 blocks a number. They lose track of you and crawl for six seconds. After two seconds they are called one at a time, half a second apart. Each is cut for 120 as it is called.", player -> {
				ServerLevel level = player.level();
				List<LivingEntity> line = Gear.nearby(level, player.position(), 20, Gear.enemies(player));
				for (int i = 0; i < line.size() && i < 12; i++) {
					LivingEntity each = line.get(i);
					if (each instanceof Mob mob) {
						mob.setTarget(null);
					}
					Acts.effect(each, MobEffects.SLOWNESS, 6, 5);
					Tasks.later(40 + i * 10, () -> {
						if (each.isAlive()) {
							act.strike(player, each, 120);
							Acts.sound(each, "block.note_block.bell", 1.0, 1.2);
						}
					});
				}
				Acts.sound(player, "block.dispenser.dispense", 1.0, 0.8);
			}));

		creatures(kit);
		site("holdline_bus_stop", "The Bus Stop", 4, "holdline_figure", "holdline_figure", "holdline_ringer");
		site("holdline_ticket_row", "The Ticket Row", 3, "holdline_ringer", "holdline_figure", "holdline_figure");
		site("holdline_timer", "The Timer", 3, "holdline_figure", "holdline_ringer", "holdline_figure");
		kit.loot("holdline_bus_stop", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("machine_biscuit", 1, 3, 0.6), Loot.rare("hold_wristband", 0.02));
		kit.loot("holdline_ticket_row", Loot.drop("minecraft:paper", 4, 12, 0.8), Loot.drop("paper_cup_tea", 1, 2, 0.5), Loot.rare("priority_ticket", 0.02));
		kit.loot("holdline_timer", Loot.drop("minecraft:clock", 1, 1, 0.35), Loot.drop("machine_biscuit", 1, 3, 0.6), Loot.drop("paper_cup_tea", 1, 2, 0.5), Loot.rare("priority_ticket", 0.02));
		kit.loot("holdline_dial", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("paper_cup_tea", 2, 4, 0.8));
		// Not placed yet: the subject, the thin point and the post wait for their hooks. Only the subject has a reward, and only it gives it.
		kit.loot("holdline_subject", Loot.drop("take_a_number", 1, 1, 1.0));
		kit.loot("holdline_post", Loot.drop("machine_biscuit", 2, 5, 0.9), Loot.drop("paper_cup_tea", 1, 3, 0.7));
	}

	private void creatures(Kit kit) {
		figure = kit.creature(MobType.define("holdline_figure", EntityTypes.ZOMBIE).name("Line Figure").hp(28).speed(0.9).every(10, mob -> {
			// It lets you cut in. Anybody who comes close enough to touch is waved past and its attention goes with them.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 9) {
				mob.setTarget(null);
				if (mob.tickCount % 40 == 0) {
					Acts.sound(mob, "entity.villager.no", 0.8, 0.7);
				}
			}
		}), Look.suit("holdline_figure").withHead());
		ringer = kit.creature(MobType.define("holdline_ringer", EntityTypes.ZOMBIE).name("Ringer").hp(22).speed(1.3).scale(0.75).every(30, mob -> {
			// It rings when you come near and goes the other way. It has never once been caught while it was answering.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 49) {
				Vec3 away = mob.position().subtract(player.position()).multiply(1, 0, 1).normalize();
				mob.setTarget(null);
				mob.getNavigation().moveTo(mob.getX() + away.x * 9, mob.getY(), mob.getZ() + away.z * 9, 1.3);
				Acts.sound(mob, "block.bell.use", 1.0, 1.6);
				Sfx.burst((ServerLevel) mob.level(), mob.getEyePosition(), ParticleTypes.NOTE, 3, 0.3);
			}
		}), Look.suit("holdline_ringer").withHead());
		MobType supervisor = kit.creature(MobType.define("holdline_supervisor", EntityTypes.VINDICATOR).name("Supervisor").hp(46).speed(1.1).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:stick").every(50, mob -> {
				// It would like to speak to your manager. The manager is a patch of floor, and it shows you which one first.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 16 && player.distanceToSqr(mob) < 1024) {
					Vec3 at = player.position();
					Telegraph.circle((ServerLevel) mob.level(), at, 3.5, 40, TAPE).onFire(() -> {
						if (player.isAlive() && player.position().distanceTo(at) < 3.6) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.1).knockback(0));
						}
						Acts.sound(mob, "block.note_block.bit", 1.2, 0.7);
					});
					Acts.sound(mob, "entity.villager.trade", 1.2, 0.7);
				}
			}), Look.suit("holdline_supervisor").withHead());
		local(figure, 6);
		local(ringer, 4);
		hunter(supervisor);
		body = kit.creature(CopyBoss.body("holdline_agent", "The Next Available Agent", EntityTypes.ZOMBIE, 2.8), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new Agent(this, level, centre, participants);
	}

	/**
	 * The Next Available Agent: a desk telephone as tall as a house with the handset left off and a cord hanging from it. It reads out
	 * a menu and strikes every number but one, fills the floor with eight bars one after another, sweeps a dial hand round and
	 * puts everybody through to somebody else. After half its health it joins the queue itself.
	 */
	private static final class Agent extends CopyBoss {
		Agent(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("priority_ticket", 0.06), rare("hold_wristband", 0.06));
			basicAttack(pct(8), 1.7);
			move(pressOne(), 1.8, 12);
			move(eightBars(), 1.6, 12);
			move(dialReturn(), 1.5, 13);
			move(circles("Transferring You", TAPE, 4, 12, Blk.of("cc:handset_plastic"), target -> {
				List<Vec3> spots = new ArrayList<>();
				spots.add(target.position());
				spots.addAll(round(boss().position(), 3, 12, boss().getRandom().nextDouble() * Math.PI));
				return spots;
			}), 1.4, 9);
			move(lanes("Queue Jump", GREEN, 2.0, 14, target -> {
				List<Vec3> ends = new ArrayList<>();
				for (Vec3 each : everyone()) {
					Vec3 way = com.civilcraft.slayer.Kit.flat(each.subtract(boss().position()));
					ends.add(boss().position());
					ends.add(boss().position().add(way.scale(30)));
				}
				return ends;
			}).fromPhase(2), 1.6, 10);
			phase(0.5, () -> {
				say("&7Due to high call volumes your wait is now longer.");
				call(ringer, 2, 9);
			});
		}

		/** Nine cells to stand on. It reads out a number and the cell it names is the only one that is not struck. */
		private Move pressOne() {
			return Move.of("Press One", (fight, target, windup) -> {
				Vec3 mid = centre();
				int safe = boss().getRandom().nextInt(9);
				say("&7For this menu press &f" + (safe + 1) + "&7.");
				for (int i = 0; i < 9; i++) {
					Vec3 at = mid.add((i % 3 - 1) * 10, 0, (i / 3 - 1) * 10);
					if (i == safe) {
						Telegraph.circle(level(), at, 4.5, windup, GREEN);
						continue;
					}
					Telegraph mark = Telegraph.circle(level(), at, 4.5, windup, TAPE);
					fight.mark(mark, () -> fight.hit(mark, pct(15), 0.6, at));
				}
			});
		}

		/** Eight lanes out from the boss, filling in one after another like signal bars. The last two are slow to come. */
		private Move eightBars() {
			return Move.of("Eight Bars", (fight, target, windup) -> {
				Vec3 at = boss().position();
				double turn = boss().getRandom().nextDouble() * Math.PI / 4;
				for (int i = 0; i < 8; i++) {
					int n = i;
					double a = turn + i * Math.PI / 4;
					Vec3 end = at.add(Math.cos(a) * 30, 0, Math.sin(a) * 30);
					Telegraph mark = Telegraph.line(level(), at, end, 3.2, windup + i * 7, i < 6 ? TAPE : DEEP);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(14), 0.6, at);
						Acts.sound(boss(), "block.note_block.pling", 1.5, 0.6 + n * 0.1);
					});
				}
			});
		}

		/** A hand sweeps once round the floor like a dial coming back, a fresh line every third of a second. Run ahead of it. */
		private Move dialReturn() {
			return Move.of("Dial Return", (fight, target, windup) -> {
				Vec3 at = boss().position();
				double start = boss().getRandom().nextDouble() * Math.PI * 2;
				int dir = boss().getRandom().nextBoolean() ? 1 : -1;
				for (int i = 0; i < 14; i++) {
					int n = i;
					fight.after(i * 7, () -> {
						double a = start + dir * n * Math.PI / 7;
						Vec3 end = at.add(Math.cos(a) * 26, 0, Math.sin(a) * 26);
						Telegraph mark = Telegraph.line(level(), at, end, 2.6, 16, GREEN);
						fight.mark(mark, () -> {
							fight.hit(mark, pct(10), 0.5, at);
							Acts.sound(boss(), "block.note_block.hat", 1.2, 0.8 + n * 0.04);
						});
					});
				}
				Acts.sound(boss(), "block.note_block.bit", 2, 0.5);
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState cream = Blk.of("smooth_quartz"), plastic = Blk.of("cc:handset_plastic"), dark = Blk.of("black_concrete"), brass = Blk.of("waxed_exposed_cut_copper"),
				glow = Blk.of("sea_lantern"), grey = Blk.of("light_gray_concrete"), bake = Blk.of("brown_concrete");
			Body phone = Body.on(boss())
				.block(dark, 0, 0.4, 0, 4.4f, 0.8f, 4.4f).block(plastic, 0, 1.6, 0, 4.0f, 1.6f, 4.0f).block(cream, 0, 3.4, 0, 3.4f, 2.0f, 3.4f)
				.block(dark, 0, 3.4, 1.72, 2.2f, 2.2f, 0.12f, 0f).block(brass, 0, 3.4, 1.8, 1.0f, 1.0f, 0.12f).block(glow, 0, 3.4, 1.84, 0.4f, 0.4f, 0.08f)
				.block(bake, 0, 5.4, 0, 3.0f, 1.0f, 2.2f).block(bake, -2.8, 6.1, 0, 1.6f, 2.0f, 2.2f).block(bake, 2.8, 6.1, 0, 1.6f, 2.0f, 2.2f)
				.block(dark, -2.8, 7.2, 0, 1.4f, 0.2f, 1.9f).block(dark, 2.8, 7.2, 0, 1.4f, 0.2f, 1.9f);
			for (int i = 0; i < 8; i++) {
				phone.block(dark, 3.9, 6.2 - i * 0.75, 0.3 * (i % 2 == 0 ? 1 : -1), 0.8f, 0.4f, 0.8f);
			}
			phone.start();
			onCleanup(phone::stop);
		}
	}
}
