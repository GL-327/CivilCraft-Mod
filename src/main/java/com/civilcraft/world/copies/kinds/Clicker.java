package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.economy.Coins;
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
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy F5, The Clicker. Subject: one hand tally counter, E-5. The ground is laid on four great drums of numbers side by side. Each
 * is hollow, a ring of flat faces with a seven bar digit raised on every top face, and the seams between them are trenches. Every
 * minute the counter above clicks. The one thing only this copy does is the roll: each click brings a fresh outcrop of ore up near
 * whoever is there, every tenth click a rarer one, and every hundredth is a rollover that makes everything new and gives anything
 * lying about to whoever is standing on it. Sneak on a top face as it clicks and the drum carries you one face round.
 */
public final class Clicker extends Copy {
	private static final String[] WHEELS = {"ones_wheel", "tens_wheel", "hundreds_wheel", "thousands_wheel"};
	private static final String[] ORES = {"clicker_ninesilver", "clicker_clickbrass", "clicker_zeroth", "clicker_carry_stone"};
	/** Ticks between clicks. */
	private static final long CLICK = 1200;
	private static final int GREY = 0xA8A8B0;
	private static final int GOLD = 0xD8B84A;
	private static final int PALE = 0xF0ECDC;
	private static final Map<UUID, List<double[]>> TRAIL = new HashMap<>();
	private static final Map<UUID, Long> SEEN = new HashMap<>();
	private static final Map<UUID, Integer> COINS = new HashMap<>();
	private static final Map<UUID, Integer> TENTH = new HashMap<>();
	private static final Map<UUID, Integer> HOLES = new HashMap<>();
	private static final Map<UUID, long[]> TURNS = new HashMap<>();
	private static final Map<UUID, Integer> COUNTDOWN = new HashMap<>();
	private static final List<Rise> RISEN = new ArrayList<>();
	private static Acts acts;
	private static MobType digit;
	private static MobType ratchet;
	private static MobType body;

	public Clicker() {
		super(Letter.F, 5, "The Clicker", 0xB59A4E);
	}

	@Override
	public String subject() {
		return "one hand tally counter, E-5. Reading 9998";
	}

	@Override
	public String subjectPlace() {
		return "clicker_the_counter";
	}

	@Override
	public String thinPointPlace() {
		return "clicker_ring_hole";
	}

	@Override
	public String postPlace() {
		return "clicker_post";
	}

	@Override
	public String arrival() {
		return "Reading: 9998. A thumb has only just come off a button.";
	}

	@Override
	public List<String> biomes() {
		return List.of(WHEELS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:clicker_wheel_shell", "cc:clicker_drum_face", "cc:clicker_ratchet_grit");
	}

	@Override
	public String bossPlace() {
		return "clicker_press_floor";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Wheels(seed);
	}

	/** What the four drums read, which is the click count taken from 9998. */
	private static int reading(long click) {
		return (int) Math.floorMod(click + 9998, 10000L);
	}

	private static String digits(int value) {
		return String.format("%04d", Math.floorMod(value, 10000));
	}

	private static void jolt(ServerPlayer player, double x, double y, double z) {
		player.setDeltaMovement(x, y, z);
		player.connection.send(new net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket(player));
	}

	/** A block or two of ore left standing out of the ground by a click, put back when it has stood long enough. */
	private record Rise(ServerLevel level, long until, BlockState ore, List<BlockPos> at, List<BlockState> was) {
	}

	/**
	 * Once a minute the counter clicks. The click is the same for everybody, read from the clock. It raises an outcrop of the copy's
	 * ore within a few steps of each person, a better one every tenth click and the best every hundredth, and a hundredth click
	 * also puts every outcrop back and hands what lies on the ground to whoever stands on it. Now and then something small goes wrong
	 * and nobody says what.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		UUID id = player.getUUID();
		List<double[]> trail = TRAIL.computeIfAbsent(id, key -> new ArrayList<>());
		trail.add(new double[] {player.getX(), player.getY(), player.getZ()});
		while (trail.size() > 61) {
			trail.remove(0);
		}
		long click = level.getGameTime() / CLICK;
		Long seen = SEEN.put(id, click);
		if (seen != null && seen != click) {
			click(player, level, click);
		}
		expire(level, click, false);
		Integer coins = COINS.get(id);
		if (coins != null) {
			if (coins > 0) {
				String purse = digits((int) (Coins.purse(id) % 10000));
				Txt.actionBar(player, "&f" + purse.charAt(0) + "  " + purse.charAt(1) + "  " + purse.charAt(2) + "  " + purse.charAt(3));
				COINS.put(id, coins - 1);
			} else {
				COINS.remove(id);
			}
		}
		int roll = level.getRandom().nextInt(1600);
		if (roll == 0) {
			// A click with no thumb: nothing is counted and everything near jumps.
			Vec3 at = player.position();
			Acts.sound(level, at, "block.stone_button.click_on", 1.8, 0.5);
			Sfx.burst(level, at.add(0, 0.2, 0), ParticleTypes.POOF, 14, 0.3);
			for (ServerPlayer near : level.players()) {
				if (near.distanceToSqr(player) < 400) {
					jolt(near, near.getDeltaMovement().x, 0.38, near.getDeltaMovement().z);
				}
			}
		} else if (roll == 1 && trail.size() >= 45) {
			// The counter goes back one and so does everyone: you are where you stood a minute ago.
			double[] was = trail.get(0);
			player.teleportTo(was[0], was[1], was[2]);
			player.resetFallDistance();
			trail.clear();
			Acts.sound(player, "block.stone_button.click_off", 1.4, 0.6);
			Txt.actionBar(player, "&7Click &f" + digits(reading(click) - 1));
		} else if (roll == 2) {
			// All four drums show the coins in your purse.
			COINS.put(id, 6);
			Acts.sound(player, "block.piston.contract", 1.0, 1.4);
		}
	}

	private void click(ServerPlayer player, ServerLevel level, long click) {
		int value = reading(click);
		Acts.sound(player, "block.stone_button.click_on", 1.0, 0.7);
		Txt.actionBar(player, "&7Click &f" + digits(value) + (value % 10 == 0 ? " &8carry" : ""));
		if (value % 100 == 0) {
			expire(level, click, true);
			Acts.sound(player, "block.piston.extend", 1.6, 0.5);
			for (ItemEntity each : level.getEntitiesOfClass(ItemEntity.class, player.getBoundingBox().inflate(3, 2, 3))) {
				each.setPos(player.getX(), player.getY(), player.getZ());
				each.setNoPickUpDelay();
			}
			if (value == 0) {
				Txt.actionBar(player, "&fThe drums roll over. &70000");
			}
		}
		int px = (int) Math.floor(player.getX()), pz = (int) Math.floor(player.getZ());
		if (player.isShiftKeyDown() && Geo.plateau(px, pz)) {
			// Riding the edge round: the face you are on goes under and the next one comes up.
			player.teleportTo(player.getX(), Geo.top(px, pz + Geo.HILL) + 1, player.getZ() + Geo.HILL);
			player.resetFallDistance();
			Acts.effect(player, MobEffects.SLOW_FALLING, 6, 1);
			Acts.sound(player, "block.grindstone.use", 1.0, 0.6);
		}
		outcrop(player, level, click, value);
		if (acts != null && Gear.setForm(player, "clicker_counter") > 0) {
			acts.buff(player, "clicker_clicked", 10, DEFENSE, 60);
		}
	}

	private void outcrop(ServerPlayer player, ServerLevel level, long click, int value) {
		int rank = value % 100 == 0 ? 3 : value % 10 == 0 ? 2 : value % 10 >= 6 ? 1 : 0;
		BlockState ore = Blk.of("cc:" + ORES[rank] + "_ore");
		int px = (int) Math.floor(player.getX()), pz = (int) Math.floor(player.getZ());
		boolean inside = Geo.hollow(px, pz) && player.getY() < Geo.top(px, pz) - 10;
		double a = level.getRandom().nextDouble() * Math.PI * 2, far = 10 + level.getRandom().nextDouble() * 16;
		int cx = (int) Math.round(player.getX() + Math.cos(a) * far), cz = (int) Math.round(player.getZ() + Math.sin(a) * far);
		int want = new int[] {7, 6, 8, 5}[rank];
		List<BlockPos> at = new ArrayList<>();
		List<BlockState> was = new ArrayList<>();
		for (int i = 0; i < want * 2 && at.size() < want; i++) {
			int x = cx + level.getRandom().nextInt(5) - 2, z = cz + level.getRandom().nextInt(5) - 2;
			BlockPos pos = inside ? new BlockPos(x, Geo.FLOOR + 1, z) : new BlockPos(x, Geo.top(x, z), z);
			if (!level.hasChunkAt(pos) || at.contains(pos)) {
				continue;
			}
			BlockState now = level.getBlockState(pos);
			if (inside ? !now.isAir() || !Geo.hollow(x, z) : now.isAir() || now.getBlock() == ore.getBlock()) {
				continue;
			}
			at.add(pos);
			was.add(now);
			if (!inside && level.getRandom().nextInt(2) == 0 && level.getBlockState(pos.above()).isAir()) {
				at.add(pos.above());
				was.add(level.getBlockState(pos.above()));
			}
		}
		if (at.isEmpty()) {
			return;
		}
		for (BlockPos pos : at) {
			level.setBlock(pos, ore, Block.UPDATE_ALL);
		}
		RISEN.add(new Rise(level, click + 15, ore, at, was));
		Vec3 middle = Vec3.atCenterOf(at.get(0));
		Sfx.burst(level, middle.add(0, 1, 0), ParticleTypes.CRIT, 20, 0.4);
		Acts.sound(level, middle, "block.anvil.land", 1.0, 0.5);
	}

	/** Puts back every outcrop that has stood long enough, or all of them when the drums roll over. */
	private static void expire(ServerLevel level, long click, boolean all) {
		for (int i = RISEN.size() - 1; i >= 0; i--) {
			Rise rise = RISEN.get(i);
			if (rise.level() != level || !all && click < rise.until()) {
				continue;
			}
			for (int k = 0; k < rise.at().size(); k++) {
				BlockPos pos = rise.at().get(k);
				if (level.hasChunkAt(pos) && level.getBlockState(pos).getBlock() == rise.ore().getBlock()) {
					level.setBlock(pos, rise.was().get(k), Block.UPDATE_ALL);
				}
			}
			RISEN.remove(i);
		}
	}

	/**
	 * The shape of the drums, which depends on position alone. Four wheels of 200 blocks sit side by side with a 12 block seam between
	 * each and the set of four repeats. Along a wheel a hill comes every 170 blocks: a flat top face 72 across, a shoulder falling
	 * to either side and a steep drop into the gap. A wheel is hollow under its hills.
	 */
	private static final class Geo {
		static final int B = 40;
		static final int WHEEL = 200;
		static final int PERIOD = WHEEL + 12;
		static final int HILL = 170;
		static final int FLOOR = B - 4;
		static final int TROUGH = B - 12;
		static final String[] SEGMENTS = {"abcdef", "bc", "abdeg", "abcdg", "bcfg", "acdfg", "acdefg", "abc", "abcdefg", "abcdfg"};

		static int wheel(int x) {
			return Math.floorMod(Math.floorDiv(x, PERIOD), 4);
		}

		static int local(int x) {
			return Math.floorMod(x, PERIOD);
		}

		static boolean seam(int x) {
			return local(x) >= WHEEL;
		}

		/** Blocks from the near edge of a wheel, or from the far edge when that is closer. */
		static int edge(int x) {
			return Math.min(local(x), WHEEL - 1 - local(x));
		}

		static int amp(int w) {
			return 58 + 8 * w;
		}

		static int shift(int w) {
			return w * 53;
		}

		static int hill(int z, int w) {
			return Math.floorDiv(z + shift(w), HILL);
		}

		/** Where along a hill, from -85 to 84, with 0 in the middle of its top face. */
		static int across(int z, int w) {
			return Math.floorMod(z + shift(w), HILL) - HILL / 2;
		}

		static double profile(int u, int a) {
			int s = Math.abs(u);
			if (s <= 36) {
				return a;
			}
			if (s <= 66) {
				return a - (s - 36) * 0.5;
			}
			if (s <= 80) {
				return Math.max(0, (a - 15) * (80 - s) / 14.0);
			}
			return 0;
		}

		/** How far the body of the wheel stands over the valley floor here, with no digit on it. */
		static int rise(int x, int z) {
			if (seam(x)) {
				return 0;
			}
			int w = wheel(x), e = edge(x);
			double p = profile(across(z, w), amp(w));
			if (e < 8) {
				p *= (e + 1) / 9.0;
			}
			return (int) Math.round(p);
		}

		static boolean plateau(int x, int z) {
			return !seam(x) && edge(x) >= 8 && Math.abs(across(z, wheel(x))) <= 36;
		}

		static int digit(int x, int z) {
			int w = wheel(x);
			return Math.floorMod(hill(z, w) + 3 * w, 10);
		}

		/** The seven bar digit raised on a top face, 36 long across the wheel and 22 wide along it. */
		static boolean numeral(int x, int z) {
			if (seam(x) || edge(x) < 8) {
				return false;
			}
			int w = wheel(x), u = across(z, w), p = local(x) - 100;
			if (Math.abs(u) > 11 || p < -18 || p > 18) {
				return false;
			}
			String on = SEGMENTS[digit(x, z)];
			boolean left = u <= -8, right = u >= 8;
			return on.indexOf('a') >= 0 && p <= -15 || on.indexOf('g') >= 0 && p >= -2 && p <= 1 || on.indexOf('d') >= 0 && p >= 15
				|| right && p <= 1 && on.indexOf('b') >= 0 || right && p >= -2 && on.indexOf('c') >= 0
				|| left && p <= 1 && on.indexOf('f') >= 0 || left && p >= -2 && on.indexOf('e') >= 0;
		}

		/** The top solid block of the ground, not counting any hole torn in it. */
		static int top(int x, int z) {
			if (seam(x)) {
				return TROUGH;
			}
			return B + rise(x, z) + (numeral(x, z) ? 3 : 0);
		}

		static boolean hollow(int x, int z) {
			return !seam(x) && edge(x) >= 3 && rise(x, z) >= 16;
		}
	}

	/**
	 * Four wheels, one biome each. Every hill is a shell of drum face over a hollow with ribs across it, a doorway in each rib, warm
	 * lamps in the ceiling and a floor of filings. The seams are trenches. Here and there the face has torn away to the hollow below.
	 */
	private static final class Wheels extends Land {
		private final BlockState face = b("cc:clicker_drum_face"), shell = b("cc:clicker_wheel_shell"), grit = b("cc:clicker_ratchet_grit"), bed = b("bedrock"),
			air = b("air"), lamp = b("shroomlight"), iron = b("iron_block"), brass = b("copper_block"), spring = b("iron_block");
		private final BlockState[] numerals = {b("cc:clicker_numeral"), b("light_gray_concrete"), b("yellow_concrete"), b("red_concrete")};

		Wheels(long seed) {
			super(seed);
		}

		@Override
		public int seaLevel() {
			return 0;
		}

		/** Whether the face is torn away here. Only on a hill, and only where the hollow is. */
		private boolean tear(int x, int z) {
			if (!Geo.hollow(x, z)) {
				return false;
			}
			Noise.Cell cell = Noise.cell(seed ^ 9, x, z, 64);
			return cell.roll(1) < 0.28 && cell.distance() < 3 + cell.roll(2) * 8;
		}

		@Override
		public int surface(int x, int z) {
			return tear(x, z) ? Geo.FLOOR : Geo.top(x, z);
		}

		@Override
		public int biome(int x, int z) {
			return Geo.wheel(x);
		}

		@Override
		public void column(Column c) {
			int x = c.x, z = c.z;
			c.set(c.minY, bed);
			if (Geo.seam(x)) {
				c.fill(c.minY + 1, Geo.TROUGH - 1, shell);
				c.set(Geo.TROUGH, grit);
				if (Math.floorMod(z, 24) < 3) {
					c.fill(Geo.TROUGH + 1, Geo.TROUGH + 7, shell);
				}
				return;
			}
			int w = Geo.wheel(x), top = Geo.top(x, z), rise = Geo.rise(x, z), s = Math.abs(Geo.across(z, w));
			boolean line = rise > 0 && (s == 37 || s == 66 || s == 67);
			BlockState skin = Geo.numeral(x, z) || line ? numerals[w] : rise > 0 ? face : grit;
			if (!Geo.hollow(x, z)) {
				c.fill(c.minY + 1, top - 1, shell);
				c.set(top, skin);
				return;
			}
			c.fill(c.minY + 1, Geo.FLOOR - 1, shell);
			c.set(Geo.FLOOR, grit);
			if (tear(x, z)) {
				return;
			}
			c.fill(top - 8, top - 1, shell);
			if (Math.floorMod(x * 7 + z * 13, 61) == 0) {
				c.set(top - 8, lamp);
			}
			c.set(top, skin);
			if (Math.floorMod(Geo.local(x), 50) < 3) {
				c.fill(Geo.FLOOR + 1, top - 9, shell);
				if (Math.floorMod(z + Geo.shift(w), 40) < 14) {
					c.fill(Geo.FLOOR + 1, Geo.FLOOR + 10, air);
				}
			}
		}

		@Override
		public void dress(Dresser d) {
			// Ones: ratchet teeth leaning all one way.
			d.scatter(0.8, 0, (x, y, z) -> d.spike(x, y, z, 2.6, d.range(6, 13), 0.35, 0.0, shell));
			// Tens: axles with a brass collar.
			d.scatter(0.6, 1, (x, y, z) -> {
				int len = d.range(8, 16);
				d.post(x, y, z, len, iron);
				d.disc(x, y + len, z, 2.6, false, brass);
			});
			// Hundreds: digits that have come off and lie about.
			d.scatter(0.9, 2, (x, y, z) -> d.blob(x, y, z, d.range(1.8, 3.4), 1.2, d.range(1.8, 3.4), 0.3, false, numerals[2]));
			// Thousands: coiled springs.
			d.scatter(0.4, 3, (x, y, z) -> d.arch(x, y - 1, z, d.range(0.0, Math.PI), d.range(12.0, 22.0), d.range(8.0, 14.0), 1.2, spring));
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("clicker_drum_face", "Drum Face", 1.6, 0, "Black enamel over brass. The numbers were printed on it by something that only knew how to print.");
		kit.block("clicker_numeral", "Numeral Paint", 1.0, 0, "White and thick. It does not come off the number it was put on.");
		kit.block("clicker_wheel_shell", "Wheel Shell", 1.8, 0, "Pressed plate, the colour of a thing nobody oils. There is room behind it.");
		kit.block("clicker_ratchet_grit", "Ratchet Grit", 0.6, 0, "Filings from a tooth that only turns one way.");
		kit.ore("clicker_ninesilver", "Ninesilver", 0, -40, 120, 0, Items.IRON_NUGGET, "Silver that stopped at nine. It is waiting for the tenth.");
		kit.ore("clicker_clickbrass", "Clickbrass", 1, -50, 110, 0, Items.COPPER_INGOT, "Brass from a spring that sounds when you bend it.");
		kit.ore("clicker_zeroth", "Zeroth", 2, -64, 70, 4, Items.QUARTZ, "White and round. It is what is left when everything has been counted out.");
		kit.ore("clicker_carry_stone", "Carry Stone", 3, -64, 20, 2, Items.AMETHYST_SHARD, "The one that goes into the next place. It is warm.");
		kit.part("clicker_carry_wheel", "Carry Wheel", Items.GOLD_NUGGET, "The small wheel that turns the next one over. It has one tooth missing and has never needed it.");

		kit.armour("clicker_counter", "Counter", new String[] {"Casing Helm", "Wheel Cuirass", "Digit Greaves", "Reset Boots"}, 0x8A8A96, 1.0,
				"Rings of digits turn on the arms and legs. The helmet is the counter's casing with one small window.", DEFENSE, 30, SPEED, 10)
			.two("Wheels. +40 Defense and +20 Speed.", DEFENSE, 40, SPEED, 20)
			.four("Carry: every tenth hit you land carries. The target and everything within three and a half blocks of it is cut for 300 and your count starts again. Each click of the copy gives you 60 Defense for ten seconds.", STRENGTH, 40)
			.on(1, Kit.onHit("Carry", 0, "With the whole set worn, every tenth hit carries and cuts everything within three and a half blocks of the target for 300.", (player, target) -> {
				if (Gear.setForm(player, "clicker_counter") <= 0) {
					return;
				}
				int n = TENTH.merge(player.getUUID(), 1, Integer::sum);
				if (n >= 10) {
					TENTH.put(player.getUUID(), 0);
					Gear.nearby(player.level(), target.position(), 3.5, Gear.enemies(player)).forEach(each -> act.strike(player, each, 300));
					Sfx.circle(player.level(), target.position().add(0, 0.3, 0), 3.5, ParticleTypes.CRIT, 30);
					Acts.sound(player, "block.stone_button.click_on", 1.4, 0.5);
				}
			})).make();

		kit.gear("clicker_rollover", "Roll-Over Blade", ItemKind.SWORD, true, "Four wheels run up the flat of it. They have been turned to nines for as long as anyone has held it.",
			List.of(Kit.click("Roll Over", 60, 3, "Three cuts in a row, each within six seconds of the last. The first is 150, the second 210 and the carry is 480 and throws everything back. Each covers five blocks in front of you.", player -> {
				long now = player.level().getGameTime();
				long[] turn = TURNS.computeIfAbsent(player.getUUID(), key -> new long[2]);
				if (now - turn[1] > 120) {
					turn[0] = 0;
				}
				turn[0]++;
				turn[1] = now;
				int step = (int) Math.min(3, turn[0]);
				double dmg = step == 1 ? 150 : step == 2 ? 210 : 480;
				if (step == 3) {
					turn[0] = 0;
				}
				Vec3 at = player.position(), look = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				Gear.nearby(player.level(), at, 5, Gear.enemies(player)).stream()
					.filter(each -> each.position().subtract(at).normalize().dot(look) > 0.2).forEach(each -> {
						act.strike(player, each, dmg);
						if (step == 3 && !Gear.resistsControl(each)) {
							Vec3 away = each.position().subtract(at).normalize();
							each.setDeltaMovement(away.x * 1.3, 0.4, away.z * 1.3);
							each.needsSync = true;
						}
					});
				Sfx.burst(player.level(), at.add(look.scale(2.5)).add(0, 1, 0), ParticleTypes.SWEEP_ATTACK, step * 2, 1.2);
				Acts.sound(player, "block.stone_button.click_on", 1.2, 0.6 + step * 0.25);
			})), DAMAGE, 205, STRENGTH, 80, CRIT_DAMAGE, 40, SPEED, 6);
		kit.gear("clicker_punch", "Ticket Punch", ItemKind.DAGGER, false, "It makes one clean hole per squeeze. It has never been asked what the holes are for.",
			List.of(Kit.onHit("Hole", 0, "Every hit punches a hole in what you hit. The fifth hole in the same target punches it out for 380.", (player, target) -> {
				if (HOLES.size() > 400) {
					HOLES.clear();
				}
				int n = HOLES.merge(target.getUUID(), 1, Integer::sum);
				if (n >= 5) {
					HOLES.remove(target.getUUID());
					act.strike(player, target, 380);
					Sfx.burst(player.level(), target.getEyePosition(), ParticleTypes.CRIT, 12, 0.3);
					Acts.sound(player, "block.iron_trapdoor.close", 1.2, 1.6);
				}
			})), DAMAGE, 150, STRENGTH, 70, CRIT_CHANCE, 20, CRIT_DAMAGE, 60, SPEED, 12);
		kit.gear("clicker_pointer", "Index Finger", ItemKind.SPEAR, false, "A long finger in three joints, held out. Whatever it points at gets looked at.",
			List.of(Kit.click("Point", 50, 7, "The spot you look at, up to fourteen blocks off, is marked and goes off a second later for 330. It goes off again a second after that for 120.", player -> {
				Vec3 at = Acts.aim(player, 14);
				act.blast(player, at, PALE, 2.4, 20, 330, hit -> {
				});
				Tasks.later(40, () -> act.blast(player, at, GOLD, 2.4, 10, 120, hit -> {
				}));
				Acts.sound(player, "block.stone_button.click_off", 1.2, 1.2);
			})), DAMAGE, 178, STRENGTH, 85, SPEED, 10);
		kit.gear("clicker_zeroer", "Zero Cleaver", ItemKind.AXE, false, "The head is a hole with an edge round it. The hole is the sharp part.",
			List.of(Kit.click("Zero Out", 55, 8, "Everything within five and a half blocks is cut for 190. A second and a half later it is all pulled in and cut again for 270.", player -> {
				ServerLevel level = player.level();
				Vec3 at = player.position();
				Gear.nearby(level, at, 5.5, Gear.enemies(player)).forEach(each -> act.strike(player, each, 190));
				Sfx.circle(level, at.add(0, 0.3, 0), 5.5, ParticleTypes.CRIT, 40);
				Acts.sound(player, "block.anvil.land", 1.2, 0.7);
				Tasks.later(30, () -> {
					Acts.pull(player, at, 6, 0.9);
					Tasks.later(8, () -> Gear.nearby(level, at, 3.5, Gear.enemies(player)).forEach(each -> act.strike(player, each, 270)));
					Sfx.circle(level, at.add(0, 0.3, 0), 3.5, ParticleTypes.POOF, 24);
				});
			})), DAMAGE, 215, STRENGTH, 95, DEFENSE, 15);
		kit.gear("clicker_tally_rod", "Tally Rod", ItemKind.STAFF, false, "A counter on a pole. Count anything twice with it and there is one more.",
			List.of(Kit.click("Count Twice", 70, 11, "Everything within four and a half blocks of the spot you look at is cut for 70, again for 70 a second later and, for the one more, for 190 a second after that.", player -> {
				ServerLevel level = player.level();
				Vec3 at = Acts.aim(player, 16);
				List<LivingEntity> near = Gear.nearby(level, at, 4.5, Gear.enemies(player));
				for (int i = 0; i < 3; i++) {
					double dmg = i == 2 ? 190 : 70;
					Tasks.later(i * 20, () -> near.forEach(each -> {
						if (each.isAlive()) {
							act.strike(player, each, dmg);
						}
					}));
				}
				Sfx.circle(level, at.add(0, 0.5, 0), 4.5, ParticleTypes.CRIT, 30);
				Acts.sound(player, "block.stone_button.click_on", 1.2, 1.0);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "clicker_pick", "Notch Pick", "It takes one tooth out of a thing at a time.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "clicker_hatchet", "Tare Axe", "Weighed at nought. It has never found anything lighter.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "clicker_scoop", "Filings Scoop", "For the grit under the teeth.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "clicker_scythe", "Reaping Hook", "The wheels turn the same way it cuts.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "clicker_reel", "Spool Rod", "A reel with a click on it. What bites is counted as it comes in.", null, INTELLIGENCE, 20);

		kit.charm("clicker_spare_nine", "Spare Nine", Items.CLOCK, "A loose wheel with only the nine on it.",
			"Every nine seconds you mend 3% of your health.", player -> {
				if (Acts.every(player, "clicker_spare_nine", 9)) {
					Acts.heal(player, 0.03);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("clicker_stuck_key", "Stuck Key", Items.TRIPWIRE_HOOK, "It will not go in all the way. It will not come out either.",
			"While you stand on the flat top of a drum you have 60 more Strength.", player -> {
				if (Acts.every(player, "clicker_stuck_key", 1) && Geo.plateau((int) Math.floor(player.getX()), (int) Math.floor(player.getZ()))) {
					act.buff(player, "clicker_stuck_key", 2.5, STRENGTH, 60);
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("clicker_ninth_loaf", "Ninth Loaf", Items.BREAD, "It is the ninth. Nobody has seen the eighth.", "Eat", "Heals 30% of your health and gives 50 more Defense for 20 seconds.", 25, player -> {
			Acts.heal(player, 0.3);
			act.buff(player, "clicker_ninth_loaf", 20, DEFENSE, 50);
		}, "minecraft:bread", 1, "minecraft:iron_nugget", 1);
		kit.food("clicker_oil_tea", "Oil Can Tea", Items.HONEY_BOTTLE, "Thin, amber and kept in the can with the long spout. It is surprisingly good.", "Drink",
			"Heals 8% of your health and gives 30 more Speed and 50 more Strength for 25 seconds.", 40, player -> {
				Acts.heal(player, 0.08);
				act.buff(player, "clicker_oil_tea", 25, SPEED, 30, STRENGTH, 50);
			}, "minecraft:glass_bottle", 1, "minecraft:sugar", 1);
		kit.odd("clicker_reset_knob", "Reset Knob", Items.STONE_BUTTON, "Turn it and everything goes back to nought. Everything has been told.",
			Kit.click("Reset", 40, 40, "Cuts everything within six blocks for 100 and puts you back where you stood thirty seconds ago.", player -> {
				List<double[]> trail = TRAIL.get(player.getUUID());
				if (trail == null || trail.size() < 5) {
					return;
				}
				double[] to = trail.get(Math.max(0, trail.size() - 31));
				ServerLevel level = player.level();
				Vec3 from = player.position();
				Gear.nearby(level, from, 6, Gear.enemies(player)).forEach(each -> act.strike(player, each, 100));
				Sfx.circle(level, from.add(0, 0.3, 0), 6, ParticleTypes.POOF, 40);
				player.teleportTo(to[0], to[1], to[2]);
				player.resetFallDistance();
				trail.clear();
				Acts.sound(player, "block.stone_button.click_off", 1.4, 0.5);
			}));

		creatures(kit);
		site("clicker_pawl_house", "The Pawl House", 4, "clicker_digit", "clicker_digit", "clicker_ratchet");
		site("clicker_spring_works", "The Spring Works", 3, "clicker_ratchet", "clicker_ratchet", "clicker_digit");
		site("clicker_reset_shed", "The Reset Shed", 3, "clicker_digit", "clicker_digit", "clicker_ratchet");
		// Subject site, thin point and post: clicker_the_counter, clicker_ring_hole, clicker_post.
		kit.loot("clicker_pawl_house", Loot.drop("minecraft:iron_nugget", 3, 9, 0.7), Loot.drop("clicker_ninth_loaf", 1, 3, 0.6), Loot.rare("clicker_spare_nine", 0.02));
		kit.loot("clicker_spring_works", Loot.drop("minecraft:glass_bottle", 2, 5, 0.7), Loot.drop("clicker_oil_tea", 1, 2, 0.5), Loot.rare("clicker_stuck_key", 0.02));
		kit.loot("clicker_reset_shed", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("clicker_ninth_loaf", 1, 2, 0.5));
		kit.loot("clicker_press_floor", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("clicker_oil_tea", 2, 4, 0.8));
		kit.loot("clicker_the_counter", Loot.drop("clicker_reset_knob", 1, 1, 1.0), Loot.drop("clicker_ninth_loaf", 2, 4, 0.8));
		kit.loot("clicker_ring_hole", Loot.drop("minecraft:iron_nugget", 3, 8, 0.7));
		kit.loot("clicker_post", Loot.drop("clicker_ninth_loaf", 2, 4, 0.8), Loot.drop("clicker_oil_tea", 1, 3, 0.7));
	}

	private void creatures(Kit kit) {
		digit = kit.creature(MobType.define("clicker_digit", EntityTypes.ZOMBIE).name("Digit").hp(24).speed(0.85).every(20, mob -> {
			// It counts down from nine while you are near and goes off at nought. Sparks show how many are left.
			UUID id = mob.getUUID();
			if (!mob.isAlive()) {
				COUNTDOWN.remove(id);
				return;
			}
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 144) {
				ServerLevel level = (ServerLevel) mob.level();
				int left = COUNTDOWN.getOrDefault(id, 9) - 1;
				if (left > 0) {
					COUNTDOWN.put(id, left);
					Sfx.burst(level, mob.position().add(0, mob.getBbHeight() + 0.4, 0), ParticleTypes.CRIT, left, 0.05);
				} else {
					COUNTDOWN.put(id, 9);
					Vec3 at = mob.position();
					Telegraph.circle(level, at, 3.5, 22, GREY).onFire(() -> {
						if (player.isAlive() && player.position().distanceTo(at) <= 3.5) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.08).knockback(0));
						}
					});
					Acts.sound(mob, "block.stone_button.click_on", 1.2, 0.5);
				}
			}
		}), Look.suit("clicker_digit").withHead());
		ratchet = kit.creature(MobType.define("clicker_ratchet", EntityTypes.ZOMBIE).name("Ratchet").hp(30).speed(0.3).every(50, mob -> {
			// It only goes forward and it goes in hops. It has never once stepped back.
			if (mob.getTarget() != null && mob.getTarget().distanceToSqr(mob) > 9 && mob.getTarget().distanceToSqr(mob) < 400) {
				Vec3 way = com.civilcraft.slayer.Kit.flat(mob.getTarget().position().subtract(mob.position()));
				mob.setDeltaMovement(way.x * 1.5, 0.4, way.z * 1.5);
				mob.needsSync = true;
				Acts.sound(mob, "block.stone_button.click_on", 1.0, 0.8);
			}
		}), Look.suit("clicker_ratchet").withHead());
		MobType reset = kit.creature(MobType.define("clicker_reset", EntityTypes.VINDICATOR).name("Reset").hp(44).speed(1.0).scale(1.1).every(70, mob -> {
			// It marks a circle under you. If you are still in it when it goes off you are put back where you stood five seconds ago.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 25 && player.distanceToSqr(mob) < 324) {
				Vec3 at = player.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 2.5, 36, GOLD).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 2.5) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.09).knockback(0));
						List<double[]> trail = TRAIL.get(player.getUUID());
						if (trail != null && trail.size() > 6) {
							double[] was = trail.get(trail.size() - 6);
							player.teleportTo(was[0], was[1], was[2]);
							player.resetFallDistance();
						}
					}
				});
				Acts.sound(mob, "block.stone_button.click_off", 1.2, 0.7);
			}
		}), Look.suit("clicker_reset").withHead());
		local(digit, 6);
		local(ratchet, 4);
		hunter(reset);
		body = kit.creature(CopyBoss.body("clicker_thumb", "The Thumb", EntityTypes.ZOMBIE, 2.8), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new TheThumb(this, level, centre, participants);
	}

	/**
	 * The Thumb: it comes down out of the sky to press the button and anything under it is pressed too. Every press turns the ground
	 * under the fight a notch. It counts presses up to a carry, clicks under everybody at once with nothing there, sends four drums
	 * across the floor with one gap and, in the second half, rolls the whole floor over strip by strip.
	 */
	private static final class TheThumb extends CopyBoss {
		TheThumb(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("clicker_reset_knob", 0.06), rare("clicker_stuck_key", 0.06));
			basicAttack(pct(9), 1.7);
			move(press(), 1.6, 10);
			move(count(), 1.5, 12);
			move(noThumb(), 1.0, 11);
			move(drums(), 1.8, 13);
			move(notch(), 1.4, 10);
			move(rollover().fromPhase(2), 2.0, 20);
			phase(0.6, () -> {
				say("&7Something is counting down from nine.");
				call(digit, 2, 9);
			});
			phase(0.3, () -> {
				say("&7The button is stuck down.");
				call(ratchet, 2, 9);
			});
		}

		/** Slides the whole floor one way. Everyone in the fight goes with it. */
		private void turn(double strength) {
			double way = boss().getRandom().nextBoolean() ? 1 : -1;
			for (ServerPlayer player : present()) {
				jolt(player, way * strength, 0.35, 0);
			}
			Acts.sound(boss(), "block.grindstone.use", 2, 0.5);
		}

		/** A circle where somebody stands, then the thumb. When it lands the ground turns. */
		private Move press() {
			return Move.of("Press", (fight, target, windup) -> {
				Vec3 at = target.position();
				Telegraph mark = Telegraph.circle(level(), at, 5, windup, GREY);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(22), 1.0, at);
					Sfx.burst(level(), at.add(0, 0.3, 0), ParticleTypes.POOF, 30, 0.6);
					Acts.sound(boss(), "block.anvil.land", 2, 0.5);
					turn(1.1);
				});
			});
		}

		/** Four presses walk out toward the target, each a little further on, and the fourth carries and is the wide one. */
		private Move count() {
			return Move.of("Count", (fight, target, windup) -> {
				Vec3 from = boss().position(), way = com.civilcraft.slayer.Kit.flat(target.position().subtract(from));
				for (int i = 1; i <= 4; i++) {
					Vec3 at = from.add(way.scale(5 + i * 5));
					double radius = i == 4 ? 7 : 3;
					double share = i == 4 ? 26 : 10;
					double pitch = 0.5 + i * 0.15;
					Telegraph mark = Telegraph.circle(level(), at, radius, windup + i * 14, i == 4 ? GOLD : GREY);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(share), 0.7, at);
						Acts.sound(boss(), "block.stone_button.click_on", 2, pitch);
					});
				}
			});
		}

		/** A click under every person at once, with nothing above it. */
		private Move noThumb() {
			return Move.of("Click", (fight, target, windup) -> {
				for (Vec3 at : everyone()) {
					Telegraph mark = Telegraph.circle(level(), at, 3.2, windup + 10, PALE);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(15), 0.4, at);
						Sfx.burst(level(), at.add(0, 0.3, 0), ParticleTypes.CRIT, 20, 0.4);
						Acts.sound(level(), at, "block.stone_button.click_on", 2.0, 0.6);
					});
				}
			});
		}

		/** Four drums sweep across the floor one after another. One lane is left free. */
		private Move drums() {
			return Move.of("Tens Over", (fight, target, windup) -> {
				Vec3 c = boss().position();
				int free = boss().getRandom().nextInt(4);
				for (int i = 0; i < 4; i++) {
					if (i == free) {
						continue;
					}
					Vec3 from = c.add(-18 + i * 12, 0, -26), to = c.add(-18 + i * 12, 0, 26);
					Telegraph mark = Telegraph.line(level(), from, to, 10, windup + i * 12, GOLD);
					fight.mark(mark, () -> fight.hit(mark, pct(20), 0.5, from));
				}
			});
		}

		/** A wide ring round the Thumb that shoves the whole floor sideways. */
		private Move notch() {
			return Move.of("Notch", (fight, target, windup) -> {
				Vec3 at = boss().position();
				Telegraph mark = Telegraph.ring(level(), at, 5, 26, windup, GREY);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(17), 0.2, at);
					turn(1.6);
				});
			});
		}

		/** The floor rolls over in strips, one after another from one side. Stand in a strip that has already gone. */
		private Move rollover() {
			return Move.of("Rollover", (fight, target, windup) -> {
				Vec3 c = boss().position();
				boolean back = boss().getRandom().nextBoolean();
				for (int i = 0; i < 6; i++) {
					double z = -22 + (back ? 5 - i : i) * 9;
					Vec3 from = c.add(-27, 0, z), to = c.add(27, 0, z);
					Telegraph mark = Telegraph.line(level(), from, to, 9, windup + i * 10, PALE);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(22), 0.5, from);
						Acts.sound(boss(), "block.piston.extend", 2, 0.5);
					});
				}
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState skin = Blk.of("pink_terracotta"), crease = Blk.of("terracotta"), nail = Blk.of("white_concrete"), case_ = Blk.of("cc:clicker_wheel_shell"),
				button = Blk.of("red_concrete"), dark = Blk.of("black_concrete");
			Body thumb = Body.on(boss())
				.block(case_, 0, 0.6, 0, 9.0f, 1.2f, 9.0f).block(button, 0, 1.4, 0, 6.0f, 0.5f, 6.0f).block(dark, 0, 1.0, 0, 6.6f, 0.2f, 6.6f)
				.block(skin, 0, 3.0, 0, 5.0f, 2.8f, 4.4f).block(skin, 0, 6.2, -0.1, 4.6f, 4.0f, 4.1f).block(crease, 0, 8.3, 0, 4.8f, 0.3f, 4.3f)
				.block(skin, 0.2, 11.0, 0.3, 4.4f, 5.0f, 3.9f).block(crease, 0.2, 13.6, 0.3, 4.6f, 0.3f, 4.1f).block(skin, 0.5, 17.0, 0.7, 4.2f, 6.0f, 3.7f)
				.block(skin, 0.8, 22.0, 1.0, 4.0f, 5.0f, 3.5f).block(nail, 0.5, 17.5, -1.6, 3.0f, 4.2f, 0.4f).block(nail, 0.8, 22.0, -1.3, 2.8f, 3.0f, 0.4f);
			thumb.start();
			onCleanup(thumb::stop);
		}
	}
}
