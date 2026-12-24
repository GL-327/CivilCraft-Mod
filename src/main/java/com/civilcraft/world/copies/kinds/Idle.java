package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.gather.Gathering;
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
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Noise;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy E7, Idle. Subject: one walking machine from D-7, engine running, cab empty. The works of one great digging machine laid out as
 * the land: conveyor belts for rivers that are still carrying, spoil heaps for hills, circular pits with bucket chains rising out of
 * them and rows of engines with every lamp on. The one thing only this copy does is to take a seat: stand still on a cab seat and the
 * machine digs for you, and at every shift bell every machine turns to a different ore.
 */
public final class Idle extends Copy {
	private static final String[] PARTS = {"belt_yard", "spoil_hills", "dig_pits", "engine_rows"};
	private static final String[] DIG = {"idle_steel", "idle_grease", "idle_bucket", "idle_brass"};
	private static final String[] DIG_NAMES = {"Idlesteel", "Greasecoal", "Bucket Iron", "Shiftbrass"};
	private static final String[] NAMES = {"Hale", "Dunmore", "Perrin", "Okafor", "Voss", "Aldous", "Penhallow", "Marchetti"};
	private static final int AMBER = 0xE0A820;
	private static final int RUST = 0xC0602A;
	private static final long SHIFT = 6000;
	private static final long QUIET = 1200;
	private static final Map<UUID, long[]> SEAT = new HashMap<>();
	private static final Map<UUID, Long> RODE = new HashMap<>();
	private static final Map<UUID, Tasks.Handle> RIDE = new HashMap<>();
	private static final Map<String, double[]> STILL = new HashMap<>();
	private static final Map<UUID, long[]> WARM = new HashMap<>();
	private static final Map<UUID, Long> CLOCKED = new HashMap<>();
	private static final Map<UUID, Long> TOUCHED = new HashMap<>();
	private static Block seatBlock;
	private static Block beltBlock;
	private static MobType jacket;
	private static MobType bucket;
	private static MobType body;

	public Idle() {
		super(Letter.E, 7, "Idle", 0xC9A227);
	}

	@Override
	public String subject() {
		return "one walking machine from D-7, engine running. Cab empty";
	}

	@Override
	public String subjectPlace() {
		return "idle_the_machine";
	}

	@Override
	public String thinPointPlace() {
		return "idle_the_gap";
	}

	@Override
	public String postPlace() {
		return "idle_post";
	}

	@Override
	public String arrival() {
		return "Reading: warm. Every engine here is running. Nobody has a hand on anything.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:idle_spoil", "cc:idle_plate", "cc:idle_belt");
	}

	@Override
	public String bossPlace() {
		return "idle_gantry";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Works(seed);
	}

	private static Block seat() {
		if (seatBlock == null) {
			seatBlock = Blk.of("cc:idle_seat").getBlock();
		}
		return seatBlock;
	}

	private static Block belt() {
		if (beltBlock == null) {
			beltBlock = Blk.of("cc:idle_belt").getBlock();
		}
		return beltBlock;
	}

	/** Where the belt lines run in z for this seed, and which way each one carries. */
	private static int beltOff(long seed) {
		return (int) Math.floorMod(Noise.hash(seed, 77, 7), 96L);
	}

	private static int beltIndex(long seed, int z) {
		return Math.floorDiv(z - beltOff(seed) + 48, 96);
	}

	private static double beltDist(long seed, int z) {
		return z - (beltOff(seed) + 96.0 * beltIndex(seed, z));
	}

	private static int beltDir(long seed, int z) {
		return (beltIndex(seed, z) & 1) == 0 ? 1 : -1;
	}

	/** The first minute of every shift, when every machine stops for the bell. */
	private static boolean quiet(ServerLevel level) {
		return level.getGameTime() % SHIFT < QUIET;
	}

	/** Which ore every machine is digging this shift. */
	private static int dig(ServerLevel level) {
		return (int) Math.floorMod(Noise.hash(level.getSeed(), level.getGameTime() / SHIFT, 5), 4L);
	}

	private static String clock(long ticks) {
		long hour = (ticks / 1000 + 6) % 24, minute = ticks % 1000 * 60 / 1000;
		return String.format("%02d:%02d", hour, minute);
	}

	/** Whether somebody has stayed about where they were since the last time this was asked for them. */
	private static boolean stood(ServerPlayer player, String key) {
		double[] last = STILL.computeIfAbsent(player.getUUID() + key, k -> new double[] {player.getX(), player.getZ()});
		boolean still = Math.hypot(player.getX() - last[0], player.getZ() - last[1]) < 0.45;
		last[0] = player.getX();
		last[1] = player.getZ();
		return still;
	}

	/**
	 * Once a second. Every shift bell stops the machines for a minute and somebody walks about between them. Stand still on a seat and
	 * the machine digs: one raw ore every few seconds, of whatever this shift is digging. Get up and it runs on without you.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		if (player.isSpectator()) {
			return;
		}
		UUID id = player.getUUID();
		long now = level.getGameTime();
		RODE.put(id, now);
		if (!RIDE.containsKey(id)) {
			RIDE.put(id, Tasks.every(2, () -> ride(player)));
		}
		long shift = now / SHIFT;
		// 0 seconds sat, 1 last shift heard, 2 tick they got up, 3 unused, 4 where the walker is.
		long[] s = SEAT.computeIfAbsent(id, k -> new long[] {0, shift, -1, 0, 0});
		if (s[1] != shift) {
			s[1] = shift;
			Acts.sound(player, "block.bell.use", 2.0, 0.6);
			Acts.sound(player, "block.bell.resonate", 1.2, 0.5);
			Txt.actionBar(player, "&7The shift bell. Every machine stops. Next it digs " + DIG_NAMES[dig(level)] + ".");
		}
		boolean quiet = quiet(level);
		if (quiet && now % SHIFT % 60 < 20) {
			s[4] += 47;
			double a = Math.toRadians(s[4]);
			Vec3 at = player.position().add(Math.cos(a) * 15, 0, Math.sin(a) * 15);
			Acts.sound(level, at, level.getRandom().nextBoolean() ? "block.gravel.step" : "block.stone.step", 1.0, 0.8);
		}
		boolean onSeat = level.getBlockState(player.getOnPos()).getBlock() == seat();
		if (onSeat && stood(player, "seat")) {
			if (s[0] == 0) {
				Txt.actionBar(player, s[2] >= 0 && now - s[2] > 1200 ? "&7The seat is warm. It was warm when you left it." : "&7You take the seat. The engine takes up.");
				Acts.sound(player, "block.lever.click", 1, 0.7);
			}
			s[0]++;
			int ore = dig(level);
			if (!quiet && s[0] % new int[] {4, 6, 8, 12}[ore] == 0) {
				Gathering.give(player, CustomItems.stack("raw_" + DIG[ore], 1));
				Acts.sound(player, "entity.item.pickup", 0.6, 0.7);
			}
			if (level.getRandom().nextInt(150) == 0) {
				radio(player, level, shift);
			}
		} else {
			stood(player, "seat");
			if (s[0] > 0) {
				s[0] = 0;
				s[2] = now;
				Txt.actionBar(player, "&7It runs on without you. What it digs goes back into the spoil.");
			}
		}
	}

	/** A cab radio reads out a name and then a time, which is when the next bell will be. */
	private static void radio(ServerPlayer player, ServerLevel level, long shift) {
		String who = level.getRandom().nextInt(5) == 0 ? player.getName().getString() : NAMES[level.getRandom().nextInt(NAMES.length)];
		player.sendSystemMessage(Txt.of("&8[cab radio] &7" + who + "."));
		Tasks.later(60, () -> player.sendSystemMessage(Txt.of("&8[cab radio] &7" + clock((shift + 1) * SHIFT) + ".")));
	}

	/** Belts are rivers that are still carrying: standing on one takes you along it, until the bell. */
	private static void ride(ServerPlayer player) {
		UUID id = player.getUUID();
		ServerLevel level = player.level();
		if (player.isRemoved() || !player.isAlive() || level.getGameTime() - RODE.getOrDefault(id, 0L) > 60) {
			Tasks.Handle self = RIDE.remove(id);
			if (self != null) {
				self.cancel();
			}
			return;
		}
		if (quiet(level) || level.getBlockState(player.getOnPos()).getBlock() != belt()) {
			return;
		}
		int dir = beltDir(level.getSeed(), (int) Math.floor(player.getZ()));
		Vec3 now = player.getDeltaMovement();
		player.setDeltaMovement(now.x + dir * 0.09, now.y, now.z);
		player.connection.send(new ClientboundSetEntityMotionPacket(player));
	}

	/**
	 * Four kinds of ground in cells about 230 blocks across, and across all of them a belt every 96 blocks. Yards are slabs of deck
	 * plate at three heights. Spoil is heaped in terraces. Pits are round with a bench for every seven blocks of depth and three bucket
	 * chains climbing out. Engine rows are hulls the size of houses with a lamp row down each side. A belt runs in a cutting, on a bridge
	 * over a pit or in a lit tunnel through a hill.
	 */
	private static final class Works extends Land {
		private static final int BASE = 84;
		private static final int BELT = 80;
		private final BlockState spoil = b("cc:idle_spoil"), plate = b("cc:idle_plate"), belt = b("cc:idle_belt"), bed = b("bedrock"), air = b("air"), iron = b("iron_block"),
			bars = b("iron_bars"), lamp = b("redstone_lamp[lit=true]"), hazard = b("yellow_concrete"), black = b("black_concrete"), gray = b("gray_concrete"),
			rawIron = b("raw_iron_block"), copper = b("weathered_copper"), glass = b("gray_stained_glass"), chain = b("iron_chain[axis=y]");

		Works(long seed) {
			super(seed);
		}

		private final class Here {
			int kind;
			double blend;
			int nat;
			int top;
			int belt;
			double dz;
			double px, pz, pitR, armA;
			double depth;

			Here(int x, int z) {
				Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 230);
				kind = (int) (cell.roll(1) * 4);
				blend = Noise.step(2, 46, cell.edge());
				double own;
				switch (kind) {
					case 0 -> {
						long sq = Noise.hash(seed ^ 3, Math.floorDiv(x, 28), Math.floorDiv(z, 28));
						own = BASE + Math.floorMod(sq, 3L) * 2;
					}
					case 1 -> {
						double q = Math.clamp(0.45 + 0.7 * Noise.layers(seed ^ 81, x, z, 130, 3), 0, 1);
						double raw = 70 * Math.pow(q, 1.3), t = raw / 6;
						int i = (int) Math.floor(t);
						own = BASE + 4 + 6 * (i + Noise.step(0.7, 0.95, t - i));
					}
					case 2 -> {
						Noise.Cell f = Noise.cell(seed ^ 31, x, z, 210);
						px = f.x();
						pz = f.z();
						pitR = 70 + f.roll(1) * 25;
						armA = f.roll(4) * Math.PI * 2;
						double t = f.distance() / pitR;
						own = BASE + 2;
						if (t < 1) {
							double raw = 56 * (1 - t) / 7;
							int i = (int) Math.floor(raw);
							depth = 7 * (i + Noise.step(0.75, 0.95, raw - i));
							own = BASE + 2 - depth;
						} else if (t < 1.15) {
							own = BASE + 2 + 4 * (1.15 - t) / 0.15;
						}
					}
					default -> own = BASE + 2;
				}
				nat = (int) Math.round(Noise.mix(BASE, own, blend));
				top = nat;
				dz = Math.abs(beltDist(seed, z));
				if (dz <= 4.5) {
					if (nat > BELT + 12) {
						belt = 2;
					} else if (nat < BELT - 3) {
						belt = 3;
					} else {
						belt = 1;
						top = BELT;
					}
				} else if (dz < 11 && nat <= BELT + 12) {
					top = Math.min(nat, (int) Math.round(BELT + 1 + (dz - 4.5) * 0.9));
				}
			}

			int open() {
				return belt == 3 ? BELT : top;
			}
		}

		@Override
		public int surface(int x, int z) {
			return new Here(x, z).open();
		}

		@Override
		public int biome(int x, int z) {
			return (int) (Noise.cell(seed ^ 1, x, z, 230).roll(1) * 4);
		}

		@Override
		public void column(Column c) {
			Here h = new Here(c.x, c.z);
			int top = h.top;
			c.set(c.minY, bed);
			c.fill(c.minY + 1, top, spoil);
			for (int y = c.minY + 2; y < top - 3; y++) {
				if (Math.floorMod(y * 2 + c.x / 9 + c.z / 7, 11) == 0) {
					c.set(y, plate);
				} else if (Math.floorMod(y * 3 + c.x + c.z, 37) == 0) {
					c.set(y, rawIron);
				}
			}
			switch (h.kind) {
				case 0 -> c.set(top, Math.floorMod(c.x, 28) == 0 || Math.floorMod(c.z, 28) == 0 ? gray : plate);
				case 1 -> {
					for (int y = Math.max(c.minY + 1, top - 40); y < top; y++) {
						if (Math.floorMod(y, 6) == 0 && Math.floorMod(y + c.x + c.z, 7) < 3) {
							c.set(y, rawIron);
						}
					}
					c.set(top, spoil);
				}
				case 2 -> {
					for (int y = Math.max(c.minY + 1, top - 6); y < top; y++) {
						c.set(y, Math.floorMod(y, 7) == 0 ? plate : spoil);
					}
					c.set(top, h.depth > 52 ? plate : spoil);
					arms(c, h);
				}
				default -> {
					c.set(top, plate);
					hull(c, h);
				}
			}
			switch (h.belt) {
				case 1 -> {
					c.set(BELT, belt);
					c.set(BELT - 1, plate);
				}
				case 2 -> {
					c.fill(BELT + 1, BELT + 5, air);
					c.set(BELT, belt);
					c.fill(BELT - 1, BELT - 1, plate);
					if (Math.floorMod(c.x, 12) == 0 && h.dz < 1) {
						c.set(BELT + 5, lamp);
					}
				}
				case 3 -> {
					c.fill(h.nat + 1, BELT + 5, air);
					c.set(BELT, belt);
					c.set(BELT - 1, plate);
					if (Math.floorMod(c.x, 14) == 0 && h.dz < 1.2) {
						c.fill(h.nat + 1, BELT - 2, iron);
					}
				}
				default -> {
					if (h.dz > 4.5 && h.dz < 6 && h.top > BELT) {
						c.set(h.top, plate);
					}
				}
			}
		}

		/** Three bucket chains climbing from the floor of a pit up past its rim, each a ladder with buckets hanging under it. */
		private void arms(Column c, Here h) {
			double dx = c.x - h.px, dz = c.z - h.pz, r = Math.hypot(dx, dz);
			if (h.pitR <= 0 || r < 8 || r > h.pitR * 1.3) {
				return;
			}
			for (int i = 0; i < 3; i++) {
				double a = h.armA + i * 2.0944;
				double along = dx * Math.cos(a) + dz * Math.sin(a), side = -dx * Math.sin(a) + dz * Math.cos(a);
				if (along < 8 || Math.abs(side) > 2.4) {
					continue;
				}
				int ya = (int) Math.round(BASE - 50 + 0.95 * (along - 8));
				c.fill(ya - 1, ya, iron);
				if (Math.abs(side) > 1.6) {
					c.set(ya + 1, bars);
				}
				int run = (int) Math.floor(along);
				if (Math.floorMod(run, 6) < 2 && Math.abs(side) < 1.5) {
					c.fill(ya - 4, ya - 2, plate);
				}
				if (Math.floorMod(run, 18) == 0 && Math.abs(side) < 0.8) {
					c.fill(h.top + 1, ya - 2, bars);
				}
			}
		}

		/** A hull the size of a house stood on the engine rows: treads, deck plate, a hazard band, a row of lamps down each side and two stacks. */
		private void hull(Column c, Here h) {
			if (h.blend < 0.5 || h.belt != 0 || h.dz < 11) {
				return;
			}
			Noise.Cell cell = Noise.cell(seed ^ 41, c.x, c.z, 90);
			boolean along = cell.roll(2) < 0.5;
			double u = along ? c.x - cell.x() : c.z - cell.z(), v = along ? c.z - cell.z() : c.x - cell.x();
			int hl = 9 + (int) (cell.roll(3) * 5), hw = 5 + (int) (cell.roll(4) * 3), height = 8 + (int) (cell.roll(5) * 7);
			if (Math.abs(u) > hl || Math.abs(v) > hw) {
				return;
			}
			int ground = h.top;
			int au = (int) Math.round(Math.abs(u)), av = (int) Math.round(Math.abs(v));
			int iu = (int) Math.round(u);
			for (int y = ground + 1; y <= ground + height; y++) {
				int rel = y - ground;
				BlockState state = plate;
				if (av >= hw - 1 && rel <= 3) {
					state = black;
				} else if (rel == height - 2) {
					state = hazard;
				} else if (av == hw && rel == height - 4 && Math.floorMod(iu, 4) == 0) {
					state = lamp;
				} else if (rel == height && Math.floorMod(iu, 6) == 0) {
					state = gray;
				} else if (av == hw && rel > 5 && rel < height - 5 && Math.floorMod(iu, 5) != 0 && Math.floorMod(rel, 3) == 0) {
					state = bars;
				}
				c.set(y, state);
			}
			if (au >= hl - 2 && av >= 2 && av <= 3) {
				c.fill(ground + height + 1, ground + height + 7, au == hl - 2 || av == 3 ? black : copper);
			}
			if (au <= 2 && av == 0) {
				c.fill(ground + height + 1, ground + height + 4, glass);
				c.set(ground + height + 5, lamp);
			}
		}

		@Override
		public void dress(Dresser d) {
			// Yards: crate stacks, lamp posts and painted pads.
			d.scatter(0.5, 0, (x, y, z) -> d.blob(x, y + 1, z, d.range(1.5, 3.0), 1.4, d.range(1.5, 3.0), 0.3, false, rawIron));
			d.scatter(0.12, 0, (x, y, z) -> {
				int h = d.range(8, 12);
				d.post(x, y + 1, z, h, bars);
				d.set(x, y + h + 1, z, lamp);
				d.set(x + 1, y + h, z, bars);
			});
			d.scatter(0.2, 0, (x, y, z) -> d.disc(x, y, z, d.range(3.5, 6.0), false, hazard));
			// Spoil: boulders of ore and cables hung off nothing.
			d.scatter(0.7, 1, (x, y, z) -> d.blob(x, y, z, d.range(2.0, 4.0), 2, d.range(2.0, 4.0), 0.4, false, d.random.nextInt(3) == 0 ? rawIron : spoil));
			d.scatter(0.1, 1, (x, y, z) -> d.hang(x, y + d.range(8, 12), z, d.range(5, 9), chain));
			// Pits: ladders of rungs left standing on the benches.
			d.scatter(0.4, 2, (x, y, z) -> d.post(x, y + 1, z, d.range(3, 6), bars));
			// Rows: lamp posts between the hulls.
			d.scatter(0.2, 3, (x, y, z) -> {
				int h = d.range(6, 10);
				d.post(x, y + 1, z, h, iron);
				d.set(x, y + h + 1, z, lamp);
			});
			d.scatter(0.4, 3, (x, y, z) -> d.disc(x, y, z, d.range(2.5, 4.0), false, hazard));
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		kit.block("idle_spoil", "Spoil", 0.7, 0, "Dug, carried and tipped. The next load is already on its way to cover it.");
		kit.block("idle_plate", "Deck Plate", 1.8, 0, "Ribbed so that boots keep their grip. Nobody has walked on it long enough to wear the ribs.");
		kit.block("idle_belt", "Belt", 0.9, 0, "Rubber over rollers, still going. Stand on it and you will be taken wherever it was taking the spoil.");
		kit.block("idle_seat", "Cab Seat", 0.6, 0, "Vinyl, cracked at the edges and warm all the way through. It holds the shape of a person.");
		kit.ore("idle_steel", "Idlesteel", 0, -20, 140, 0, Items.IRON_NUGGET, "Steel that has been running a long time. It is smooth in the places where hands would go.");
		kit.ore("idle_grease", "Greasecoal", 1, -40, 120, 0, Items.CHARCOAL, "Coal with the grease still in it. It burns slowly and smells of somebody's lunch.");
		kit.ore("idle_bucket", "Bucket Iron", 2, -64, 40, 2, Items.IRON_INGOT, "Iron from the lip of a bucket, scoured bright by what it carried. It is still a little full.");
		kit.ore("idle_brass", "Shiftbrass", 3, -64, 0, 1, Items.GOLD_NUGGET, "Brass from a bell. It rings quietly when it is picked up, as it would at the end of a shift.");
		kit.part("idle_handle", "Dead Man's Handle", Items.LEVER, "The control that stops the machine when the driver lets go. It is still warm from a hand.");

		kit.armour("idle_cab", "Cab Rig", new String[] {"Windscreen Visor", "Cab Shell", "Pedal Greaves", "Track Shoes"}, 0xC9A227, 1.2,
				"A driver's cab built round the chest with a seat back behind the head and a lever standing out of each shoulder. Somebody left the heater on.", STRENGTH, 30, DEFENSE, 20)
			.two("Cab Heater. +50 Defense and +30 Health.", DEFENSE, 50, HEALTH, 30)
			.four("Warm Engine: every second you go without landing a hit builds warmth, up to six. Each is 12 Defense. Your next hit spends all of it and is cut for 80 more for each.", STRENGTH, 40)
			.always(player -> {
				if (!Acts.every(player, "idle_warm", 1)) {
					return;
				}
				long[] w = WARM.computeIfAbsent(player.getUUID(), key -> new long[] {0, 0});
				if (player.level().getGameTime() - w[1] > 40 && w[0] < 6) {
					w[0]++;
				}
				if (w[0] > 0) {
					act.buff(player, "idle_warm", 2.5, DEFENSE, 12 * (int) w[0]);
				}
			})
			.on(0, Kit.sneak("Dead Man's Brake", 40, 20, "Everything hunting you within eight blocks is slowed almost to a stop for three seconds and you have 100 more Defense for the same time.", player -> {
				ServerLevel level = player.level();
				act.buff(player, "idle_brake", 3, DEFENSE, 100);
				Gear.nearby(level, player.position(), 8, Gear.enemies(player)).forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Acts.effect(each, MobEffects.SLOWNESS, 3, 6);
					}
				});
				Sfx.circle(level, player.position().add(0, 0.3, 0), 8, ParticleTypes.CLOUD, 40);
				Acts.sound(player, "block.anvil.use", 1.2, 0.6);
			}))
			.on(1, Kit.onHit("Spend", 0, "With the whole set worn a hit spends all the warmth and is cut for 80 more for each of it.", (player, target) -> {
				if (Gear.setForm(player, "idle_cab") <= 0) {
					return;
				}
				long[] w = WARM.computeIfAbsent(player.getUUID(), key -> new long[] {0, 0});
				w[1] = player.level().getGameTime();
				if (w[0] > 0) {
					act.strike(player, target, 80 * w[0]);
					Sfx.burst(player.level(), target.position().add(0, 1, 0), ParticleTypes.FLAME, 8 + (int) w[0] * 2, 0.3);
					Acts.sound(player, "block.anvil.land", 0.8, 0.5);
					w[0] = 0;
				}
			})).winged().make();

		kit.gear("idle_dipper_tooth", "Dipper Tooth", ItemKind.SWORD, true, "One tooth off a bucket. It is the size of a sword because that was all the machine had left to give.",
			List.of(Kit.click("Dig In", 60, 9, "A cut eight blocks long for 215. Everything it catches is dragged to the far end and slowed for three seconds.", player -> {
				List<LivingEntity> hit = act.lance(player, AMBER, 8, 1.6, 215);
				Vec3 end = Acts.aim(player, 8);
				hit.forEach(each -> {
					if (!Gear.resistsControl(each)) {
						each.setDeltaMovement(end.subtract(each.position()).scale(0.25).add(0, 0.1, 0));
						each.needsSync = true;
					}
					Acts.effect(each, MobEffects.SLOWNESS, 3, 2);
				});
				Acts.sound(player, "block.gravel.break", 1.2, 0.6);
			})), DAMAGE, 205, STRENGTH, 85, CRIT_DAMAGE, 40, DEFENSE, 20);
		kit.gear("idle_feeler_gauge", "Feeler Gauge", ItemKind.DAGGER, false, "A fan of thin blades for measuring a gap. This one has found them all.",
			List.of(Kit.onHit("Gap", 0, "A target nobody has hit for five seconds takes 260 more.", (player, target) -> {
				long now = player.level().getGameTime();
				Long last = TOUCHED.put(target.getUUID(), now);
				if (TOUCHED.size() > 2000) {
					TOUCHED.clear();
				}
				if (last == null || now - last > 100) {
					act.strike(player, target, 260);
					Sfx.burst(player.level(), target.position().add(0, 1, 0), ParticleTypes.CRIT, 12, 0.3);
				}
			})), DAMAGE, 148, STRENGTH, 70, CRIT_CHANCE, 22, CRIT_DAMAGE, 55, SPEED, 12);
		kit.gear("idle_boom_pole", "Boom Pole", ItemKind.SPEAR, false, "The long arm of a machine, cut down to carry. It still swings back when it has reached.",
			List.of(Kit.click("Reach", 50, 9, "A lance fourteen blocks long for 235. A second later the pole swings back and cuts what it caught again for 150.", player -> {
				List<LivingEntity> hit = act.lance(player, RUST, 14, 1.2, 235);
				Acts.sound(player, "block.piston.extend", 1.2, 0.7);
				Tasks.later(20, () -> hit.forEach(each -> {
					if (each.isAlive()) {
						act.strike(player, each, 150);
						Sfx.burst(player.level(), each.position().add(0, 1, 0), ParticleTypes.SWEEP_ATTACK, 2, 0.3);
					}
				}));
			})), DAMAGE, 182, STRENGTH, 85, SPEED, 10);
		kit.gear("idle_slewing_spanner", "Slewing Spanner", ItemKind.AXE, false, "The spanner for the ring the whole cab turns on. It has one setting and the setting is quarter.",
			List.of(Kit.click("Quarter Turn", 55, 8, "Four cuts go round you a quarter turn apart, a third of a second each and three blocks out. Each is 150 across two and a half blocks.", player -> {
				Vec3 at = player.position(), look = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				double start = Math.atan2(look.z, look.x);
				for (int i = 0; i < 4; i++) {
					double a = start + Math.PI / 2 * i;
					Vec3 spot = at.add(Math.cos(a) * 3, 0, Math.sin(a) * 3);
					act.blast(player, spot, AMBER, 2.5, 6 + i * 7, 150, hit -> {
					});
				}
				Acts.sound(player, "block.grindstone.use", 1.2, 0.7);
			})), DAMAGE, 214, STRENGTH, 95, DEFENSE, 15);
		kit.gear("idle_tannoy", "Tannoy", ItemKind.STAFF, false, "A horn speaker on a pole. It says one word and everybody arrives.",
			List.of(Kit.click("All Hands", 70, 12, "A circle five blocks wide where you look. Everything within eight blocks of it is called in. It stays six seconds and cuts what is inside for 70 twice a second.", player -> {
				Vec3 at = Acts.aim(player, 18);
				Acts.pull(player, at, 8, 0.8);
				Acts.patch(player, at, AMBER, 2.5, 120, each -> {
					act.strike(player, each, 70);
					Acts.effect(each, MobEffects.GLOWING, 2, 1);
				});
				Sfx.circle(player.level(), at.add(0, 0.5, 0), 2.5, ParticleTypes.NOTE, 20);
				Acts.sound(player, "block.note_block.bass", 1.4, 0.5);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "idle_face_pick", "Face Pick", "For the face the machine has not got to yet.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "idle_clearing_axe", "Clearing Axe", "Clears a way for the belt. There was never any belt here.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "idle_spoil_spade", "Spoil Spade", "Square, so that what it lifts stays lifted.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "idle_grading_hoe", "Grading Hoe", "It levels the ground to a gradient somebody wrote down.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "idle_cable_rod", "Cable Rod", "Armoured cable on a drum. What bites has been in the cutting a long time.", null, INTELLIGENCE, 20);

		kit.charm("idle_time_sheet", "Time Sheet", Items.PAPER, "Every shift is signed for. The signature is always the one before.",
			"At every shift bell you mend 30% of your health.", player -> {
				long shift = player.level().getGameTime() / SHIFT;
				Long was = CLOCKED.put(player.getUUID(), shift);
				if (was != null && was != shift) {
					Acts.heal(player, 0.3);
					Acts.sound(player, "block.bell.use", 0.8, 1.2);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("idle_hivis_vest", "Hi-Vis Vest", Items.LEATHER, "Yellow and reflective. Still the only thing here that anyone could see.",
			"While you stand still you have 80 more Defense.", player -> {
				if (stood(player, "vest")) {
					act.buff(player, "idle_vest", 2, DEFENSE, 80);
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("idle_shift_sandwich", "Shift Sandwich", Items.BREAD, "Wrapped in the paper from the last one. Wrapped by someone who never ate it.", "Eat", "Heals 35% of your health and gives 50 more Strength for 20 seconds.", 25, player -> {
			Acts.heal(player, 0.35);
			act.buff(player, "idle_sandwich", 20, STRENGTH, 50);
		}, "minecraft:bread", 1, "minecraft:cooked_beef", 1);
		kit.food("idle_flask_tea", "Flask Tea", Items.HONEY_BOTTLE, "Hot. It has been hot for a while. The flask has no lid and nothing has spilled.", "Drink",
			"Heals 10% of your health and gives 50 more Speed and 40 more Defense for 30 seconds.", 40, player -> {
				Acts.heal(player, 0.1);
				act.buff(player, "idle_tea", 30, SPEED, 50, DEFENSE, 40);
			}, "minecraft:glass_bottle", 1, "minecraft:coal", 1);
		kit.odd("idle_shift_card", "Shift Card", Items.NAME_TAG, "Punch in and the next one takes over. The next one is always you.",
			Kit.click("Hand Over", 50, 25, "Swaps places with the nearest enemy you are looking at within fourteen blocks. It is cut for 120 and stays dazed for two seconds where you were.", player -> {
				ServerLevel level = player.level();
				Vec3 eye = player.getEyePosition(), look = player.getLookAngle();
				LivingEntity pick = Gear.nearby(level, player.position(), 14, Gear.enemies(player)).stream()
					.filter(each -> each.position().add(0, 1, 0).subtract(eye).normalize().dot(look) > 0.9)
					.min((a, b) -> Double.compare(a.distanceToSqr(player), b.distanceToSqr(player))).orElse(null);
				if (pick == null || Gear.resistsControl(pick)) {
					return;
				}
				Vec3 mine = player.position(), theirs = pick.position();
				player.teleportTo(theirs.x, theirs.y, theirs.z);
				pick.teleportTo(mine.x, mine.y, mine.z);
				pick.needsSync = true;
				act.strike(player, pick, 120);
				Acts.effect(pick, MobEffects.SLOWNESS, 2, 6);
				Sfx.burst(level, mine.add(0, 1, 0), ParticleTypes.CLOUD, 12, 0.4);
				Acts.sound(player, "block.iron_door.close", 1.2, 0.6);
			}));

		creatures(kit);
		site("idle_operator_cab", "The Operator's Cab", 4, "idle_jacket", "idle_jacket", "idle_bucket");
		site("idle_belt_head", "The Belt Head", 3, "idle_bucket", "idle_bucket", "idle_jacket");
		site("idle_grease_store", "The Grease Store", 2, "idle_jacket", "idle_bucket", "idle_bucket");
		site("idle_time_clock", "The Time Clock", 2, "idle_jacket", "idle_jacket", "idle_bucket");
		kit.loot("idle_operator_cab", Loot.drop("minecraft:coal", 3, 8, 0.7), Loot.drop("idle_flask_tea", 1, 3, 0.6), Loot.rare("idle_hivis_vest", 0.02));
		kit.loot("idle_belt_head", Loot.drop("minecraft:iron_nugget", 4, 12, 0.7), Loot.drop("idle_shift_sandwich", 1, 3, 0.5), Loot.rare("idle_time_sheet", 0.02));
		kit.loot("idle_grease_store", Loot.drop("minecraft:charcoal", 3, 9, 0.7), Loot.drop("idle_flask_tea", 1, 2, 0.5));
		kit.loot("idle_time_clock", Loot.drop("minecraft:paper", 3, 9, 0.7), Loot.drop("idle_shift_sandwich", 1, 2, 0.5), Loot.rare("idle_time_sheet", 0.02));
		kit.loot("idle_gantry", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("idle_shift_sandwich", 2, 4, 0.8));
		kit.loot("idle_the_machine", Loot.drop("idle_shift_card", 1, 1, 1.0), Loot.drop("idle_shift_sandwich", 2, 4, 0.8));
		kit.loot("idle_the_gap", Loot.drop("minecraft:iron_nugget", 3, 8, 0.7));
		kit.loot("idle_post", Loot.drop("idle_shift_sandwich", 2, 4, 0.8), Loot.drop("idle_flask_tea", 1, 3, 0.7));
	}

	private void creatures(Kit kit) {
		jacket = kit.creature(MobType.define("idle_jacket", EntityTypes.ZOMBIE).name("Empty Jacket").hp(24).speed(0.85).every(120, mob -> {
			// It was over a seat a moment ago. Now it is behind you.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 36 && player.distanceToSqr(mob) < 400) {
				Vec3 look = player.getLookAngle();
				Vec3 at = player.position().subtract(look.x * 2.2, 0, look.z * 2.2);
				Acts.sound(mob, "block.iron_door.close", 1.0, 0.6);
				mob.teleportTo(at.x, at.y, at.z);
			}
		}), Look.suit("idle_jacket").withHead());
		bucket = kit.creature(MobType.define("idle_bucket", EntityTypes.ZOMBIE).name("Loose Bucket").hp(20).speed(1.0).every(100, mob -> {
			// It marks where you stand, comes down there and takes whatever is under it.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 16 && player.distanceToSqr(mob) < 324) {
				Vec3 at = player.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 2.4, 30, RUST).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 2.4) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.07).knockback(0));
					}
					if (mob.isAlive()) {
						mob.teleportTo(at.x, at.y, at.z);
					}
				});
				Acts.sound(mob, "block.chain.hit", 1.2, 0.6);
			}
		}), Look.suit("idle_bucket").withHead());
		MobType foreman = kit.creature(MobType.define("idle_foreman", EntityTypes.VINDICATOR).name("Foreman").hp(46).speed(1.0).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:iron_axe").every(70, mob -> {
				// It is counting heads. The ring it stands in is the count and it is always one more than you thought.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 196) {
					Vec3 at = mob.position();
					Telegraph.ring((ServerLevel) mob.level(), at, 2.5, 6.5, 34, AMBER).onFire(() -> {
						double d = player.position().distanceTo(at);
						if (player.isAlive() && d >= 2.5 && d <= 6.5) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.09).knockback(0));
						}
					});
					Acts.sound(mob, "block.bell.use", 1.0, 1.4);
				}
			}), Look.suit("idle_foreman").withHead());
		local(jacket, 6);
		local(bucket, 4);
		hunter(foreman);
		body = kit.creature(CopyBoss.body("idle_handle_body", "The Dead Man's Handle", EntityTypes.ZOMBIE, 3.0), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new TheHandle(this, level, centre, participants);
	}

	/**
	 * The Dead Man's Handle: the biggest machine, which never stops because nobody is holding the control that would stop it. It
	 * takes very little from a blow. Whoever crouches at the lever on its back slows it, and the longer the lever is held the nearer
	 * the machine comes to stopping: thirty-six seconds held brings it all the way down, whatever else has been done to it.
	 */
	private static final class TheHandle extends CopyBoss {
		private static final int HOLD = 720;
		private int held;
		private boolean grip;

		TheHandle(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("idle_shift_card", 0.06), rare("idle_hivis_vest", 0.06));
			basicAttack(pct(8), 1.6);
			move(buckets(), 1.6, 11);
			move(bell(), 1.5, 15);
			move(lanes("Belt", AMBER, 2.4, 14, target -> {
				Vec3 way = com.civilcraft.slayer.Kit.flat(target.position().subtract(boss().position()));
				Vec3 side = new Vec3(-way.z, 0, way.x).scale(5);
				Vec3 a = boss().position().add(side), b = boss().position().subtract(side);
				return List.of(a, a.add(way.scale(30)), b, b.add(way.scale(30)));
			}), 1.4, 9);
			move(circles("Spoil", RUST, 3.5, 12, Blk.of("cc:idle_spoil"), target -> {
				List<Vec3> spots = round(target.position(), 5, 4.5, boss().getRandom().nextDouble() * 6);
				spots.add(target.position());
				return spots;
			}), 1.4, 10);
			move(slew().fromPhase(2), 1.8, 12);
			move(runaway().fromPhase(2), 1.6, 18);
			phase(0.6, () -> {
				say("&7A lamp comes on that was already on.");
				call(jacket, 2, 9);
			});
			phase(0.3, () -> {
				say("&7Somebody is walking between the machines. It is not the bell.");
				call(bucket, 2, 9);
			});
		}

		/** Six circles march out toward whoever it is looking at, each coming down a half second after the last. */
		private Move buckets() {
			return Move.of("Bucket Chain", (fight, target, windup) -> {
				Vec3 from = boss().position(), way = com.civilcraft.slayer.Kit.flat(target.position().subtract(from));
				for (int i = 0; i < 6; i++) {
					Vec3 at = from.add(way.scale(5 + i * 4.5));
					Telegraph mark = Telegraph.circle(level(), at, 2.6, windup + i * 8, RUST);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(13), 0.7, at);
						Acts.sound(boss(), "block.anvil.land", 1.2, 0.5);
					});
				}
			});
		}

		/** Two rings of bell go out one after the other and then the machine stands still for three seconds, as it does at every shift. */
		private Move bell() {
			return Move.of("Shift Bell", (fight, target, windup) -> {
				Vec3 at = boss().position();
				double[][] bands = {{3, 7}, {10, 14}};
				for (int i = 0; i < bands.length; i++) {
					Telegraph mark = Telegraph.ring(level(), at, bands[i][0], bands[i][1], windup + i * 16, AMBER);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(17), 0.8, at);
						Acts.sound(boss(), "block.bell.use", 2.5, 0.5);
					});
				}
				fight.after((int) Math.round(windup + 40), () -> {
					say("&7The bell. Every machine stops.");
					fight.stun(60);
				});
			});
		}

		/** Four lines through the machine, a slow eighth of a turn apart. */
		private Move slew() {
			return Move.of("Slew", (fight, target, windup) -> {
				Vec3 at = boss().position();
				double base = boss().getRandom().nextDouble() * Math.PI;
				for (int i = 0; i < 4; i++) {
					double a = base + i * Math.PI / 4;
					Vec3 d = new Vec3(Math.cos(a), 0, Math.sin(a)).scale(17);
					Telegraph mark = Telegraph.line(level(), at.add(d), at.subtract(d), 2.4, windup + i * 14, RUST);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(16), 0.8, at);
						Acts.sound(boss(), "block.grindstone.use", 2, 0.5);
					});
				}
			});
		}

		/** It marks a lane at whoever it faces and then goes down it without waiting. */
		private Move runaway() {
			return Move.of("Runaway", (fight, target, windup) -> {
				Vec3 from = boss().position(), way = com.civilcraft.slayer.Kit.flat(target.position().subtract(from));
				Telegraph mark = Telegraph.line(level(), from, from.add(way.scale(20)), 3.2, windup, AMBER);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(24), 1.0, from);
					boss().setDeltaMovement(way.x * 1.6, 0.1, way.z * 1.6);
					boss().needsSync = true;
					Acts.sound(boss(), "entity.generic.explode", 1.5, 0.6);
				});
			});
		}

		@Override
		protected double damageTakenScale() {
			return grip || stunned() ? 1.0 : 0.35;
		}

		/** The lever stands behind the cab. Crouch within two and a half blocks of it and the machine slows and the hold fills. */
		@Override
		protected void tickBody() {
			super.tickBody();
			net.minecraft.world.entity.Mob machine = boss();
			double a = Math.toRadians(machine.yBodyRot);
			Vec3 lever = machine.position().add(Math.sin(a) * 3.6, 0, -Math.cos(a) * 3.6);
			List<ServerPlayer> holders = present().stream()
				.filter(each -> each.isAlive() && !each.isSpectator() && each.isShiftKeyDown() && each.position().distanceTo(lever) < 2.6).toList();
			grip = !holders.isEmpty();
			long now = level().getGameTime();
			if (!grip) {
				if (now % 20 == 0) {
					Acts.effect(machine, MobEffects.SPEED, 2, 1);
				}
				return;
			}
			if (now % 10 == 0) {
				Acts.effect(machine, MobEffects.SLOWNESS, 1, 5);
			}
			int step = holders.size() > 1 ? 2 : 1;
			held += step;
			machine.setHealth(Math.max(0f, machine.getHealth() - (float) (machine.getMaxHealth() * step / HOLD)));
			if (held % 100 < step) {
				credit(holders);
				say("&7The lever is down. " + Math.min(100, held * 100 / HOLD) + "%.");
			}
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState plate = Blk.of("cc:idle_plate"), hazard = Blk.of("yellow_concrete"), tread = Blk.of("black_concrete"), lamp = Blk.of("redstone_lamp[lit=true]"),
				glass = Blk.of("gray_stained_glass"), iron = Blk.of("iron_block"), knob = Blk.of("red_concrete"), grey = Blk.of("gray_concrete");
			Body machine = Body.on(boss())
				.block(tread, -2.6, 0.9, 0.2, 1.8f, 1.8f, 7.0f).block(tread, 2.6, 0.9, 0.2, 1.8f, 1.8f, 7.0f)
				.block(plate, 0, 2.4, 0, 3.8f, 2.2f, 6.0f).block(hazard, 0, 3.55, 0, 3.9f, 0.25f, 6.1f)
				.block(plate, 0, 4.7, 1.2, 2.4f, 1.8f, 2.2f).block(glass, 0, 4.9, 2.35, 2.0f, 0.9f, 0.15f).block(lamp, 0, 5.8, 1.2, 0.5f, 0.4f, 0.5f)
				.block(iron, 0, 5.2, 4.2, 0.9f, 0.9f, 5.0f).block(iron, 0, 5.4, 7.0, 0.8f, 0.8f, 0.8f)
				.block(hazard, 1.7, 5.4, 7.0, 0.7f, 0.7f, 0.7f).block(hazard, -1.7, 5.4, 7.0, 0.7f, 0.7f, 0.7f)
				.block(hazard, 0, 7.1, 7.0, 0.7f, 0.7f, 0.7f).block(hazard, 0, 3.7, 7.0, 0.7f, 0.7f, 0.7f)
				.block(hazard, 1.2, 6.6, 7.0, 0.7f, 0.7f, 0.7f).block(hazard, -1.2, 6.6, 7.0, 0.7f, 0.7f, 0.7f)
				.block(hazard, 1.2, 4.2, 7.0, 0.7f, 0.7f, 0.7f).block(hazard, -1.2, 4.2, 7.0, 0.7f, 0.7f, 0.7f)
				.block(grey, 1.0, 5.6, -1.8, 0.5f, 2.8f, 0.5f).block(grey, -1.0, 5.6, -1.8, 0.5f, 2.8f, 0.5f)
				.block(hazard, 0, 3.5, -3.3, 1.4f, 0.5f, 0.8f).block(iron, 0, 4.4, -3.6, 0.25f, 1.6f, 0.25f).block(knob, 0, 5.3, -3.6, 0.7f, 0.5f, 0.7f);
			machine.start();
			onCleanup(machine::stop);
		}
	}
}
