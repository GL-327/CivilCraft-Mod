package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.data.JsonStore;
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
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Copy E10, Lamplit. Subject: the one lamp on the last island in D10. Only what a lamp lights is there. The land is a function of
 * position that nobody has poured: it stands as blocks only where light is, a slab of ground forms round whatever is carried and
 * goes back to nothing behind it. A lamp hung and left burning holds the ground round it for as long as it has oil, and ground that
 * has been held for twenty minutes stays for good. Past every lamp there is nothing to stand on and a fall ends at the nearest lamp.
 */
public final class Lamplit extends Copy {
	private static final String SET = "lamplit_lamplighter";
	private static final int BASE = 70;
	private static final int DEPTH = 7;
	private static final int ARRIVAL = 15;
	private static final int HAND = 12;
	private static final int VANILLA = 8;
	private static final int HEAD = 6;
	private static final int FULL = 11;
	private static final int HELD = 10;
	private static final int FADE = 120;
	private static final int BUDGET = 110;
	private static final int MAX_LAMPS = 24;
	private static final long OIL = 36000;
	private static final long STAY = 24000;
	private static final long REGROW = 24000;
	private static final int AMBER = 0xF2C14E;
	private static final int PALE = 0xEDE6D2;
	private static final int[][] OFFSETS = offsets(26);
	private static final JsonStore<Store> STORE = JsonStore.open("lamplit.json", Store.class, Store::new);

	/** A lamp somebody hung. It holds the ground round it while it burns and keeps it for good once it has burned long enough. */
	static final class Hung {
		int x;
		int y;
		int z;
		long born;
		long out;
		boolean burning = true;
		boolean settled;
	}

	static final class Store {
		List<Hung> lamps = new ArrayList<>();
		/** When each ore was last put into the ground, by block position, so a mined one grows back slowly and not at once. */
		Map<String, Long> spent = new HashMap<>();
	}

	/** Ground this session formed, by column: the top and the tick it was last lit. */
	private static final Map<Long, long[]> FORMED = new HashMap<>();
	/** Where each person's light is: x, y, z, radius and the tick it was seen. */
	private static final Map<UUID, double[]> CARRY = new HashMap<>();
	private static final Map<UUID, Long> SNUFFED = new HashMap<>();
	private static final Map<UUID, Long> BRIGHT = new HashMap<>();
	private static final Map<UUID, Long> OILED = new HashMap<>();
	private static final Map<UUID, BlockPos> BULB = new HashMap<>();
	private static final Map<UUID, Integer> SNUFFS = new HashMap<>();
	private static final Map<UUID, Long> WANDER = new HashMap<>();
	/** Lights that are not carried: x, y, z, radius and the tick they end. */
	private static final List<double[]> PULSES = new ArrayList<>();
	private static final Map<BlockPos, Long> BULBS = new HashMap<>();
	private static @Nullable Dark dark;
	private static @Nullable ServerLevel home;
	private static long swept = -1000;
	private static boolean ticking;
	private static Acts acts;
	private static MobType snuffer;
	private static MobType oilMoth;
	private static MobType outsider;
	private static MobType body;

	public Lamplit() {
		super(Letter.E, 10, "Lamplit", 0xF2C14E);
	}

	@Override
	public String subject() {
		return "the one lamp on the last island in D-10. Lit";
	}

	@Override
	public String subjectPlace() {
		return "lamplit_the_lamp";
	}

	@Override
	public String thinPointPlace() {
		return "lamplit_outside";
	}

	@Override
	public String postPlace() {
		return "lamplit_post";
	}

	@Override
	public String arrival() {
		return "Reading: dark. One lamp, a circle of ground round it and nothing that has been lit since.";
	}

	@Override
	public List<String> biomes() {
		return List.of("wick_fields", "oil_marsh", "glass_downs", "moth_heath");
	}

	@Override
	public List<String> rock() {
		return List.of("cc:lamplit_loam", "cc:lamplit_cinder", "cc:lamplit_scalecrust", "tuff");
	}

	@Override
	public String bossPlace() {
		return "lamplit_the_brightest";
	}

	@Override
	public boolean floats() {
		return true;
	}

	/** There is no ground past the edge of a light, so what lives here steps up at the edge of one. */
	@Override
	public double nearest() {
		return 7;
	}

	@Override
	public double furthest() {
		return 20;
	}

	@Override
	public double calm() {
		return 11;
	}

	/** One lamp's worth of ground is not big enough for the crowd of another copy. */
	@Override
	public int crowd() {
		return 6;
	}

	@Override
	public @Nullable BlockPos arrivalHint() {
		return new BlockPos(0, 0, 0);
	}

	@Override
	public Land land(long seed, Ground original) {
		dark = new Dark(seed);
		return dark;
	}

	// the ground that is only there when it is lit

	private static int[][] offsets(int radius) {
		List<int[]> list = new ArrayList<>();
		for (int dx = -radius; dx <= radius; dx++) {
			for (int dz = -radius; dz <= radius; dz++) {
				if (dx * dx + dz * dz <= radius * radius) {
					list.add(new int[] {dx, dz});
				}
			}
		}
		list.sort(Comparator.comparingInt(o -> o[0] * o[0] + o[1] * o[1]));
		return list.toArray(new int[0][]);
	}

	/**
	 * The land as it would be if it were all there: four kinds of ground in cells about 210 blocks across, each a slab seven blocks
	 * deep. Only the first fifteen blocks round the way in are ever laid by the world. The rest is put down by {@link #form} when
	 * a light comes and taken up by {@link #unform} when it has gone.
	 */
	private static final class Dark extends Land {
		private final BlockState turf = b("cc:lamplit_turf"), loam = b("cc:lamplit_loam"), cinder = b("cc:lamplit_cinder"), crust = b("cc:lamplit_scalecrust"),
			tuff = b("tuff"), oilPool = b("black_concrete"), calcite = b("calcite"), wick = b("cc:lamplit_wickstone_ore"), silver = b("cc:lamplit_oilsilver_ore"),
			glass = b("cc:lamplit_mantleglass_ore"), dust = b("cc:lamplit_mothdust_ore"), wall = b("stone_brick_wall"), lantern = b("lantern");

		Dark(long seed) {
			super(seed);
		}

		int biomeAt(int x, int z) {
			return (int) (Noise.cell(seed ^ 1, x, z, 210).roll(1) * 4);
		}

		boolean pool(int x, int z) {
			return biomeAt(x, z) == 1 && Noise.at(seed ^ 7, x, z, 20) > 0.35;
		}

		int height(int x, int z) {
			Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 210);
			int kind = (int) (cell.roll(1) * 4);
			double own;
			switch (kind) {
				case 0 -> own = BASE + 3 + 4 * Noise.at(seed ^ 2, x, z, 60);
				case 1 -> own = BASE - 2 + 2 * Noise.at(seed ^ 3, x, z, 30) - (pool(x, z) ? 1 : 0);
				case 2 -> own = BASE + 6 + 26 * Math.pow(Math.max(0, 0.5 + 0.5 * Noise.layers(seed ^ 4, x, z, 90, 3)), 1.5);
				default -> own = BASE + 12 + 10 * Noise.at(seed ^ 5, x, z, 70) + 4 * Noise.ridge(seed ^ 6, x, z, 40);
			}
			double h = Noise.mix(BASE + 2, own, Noise.step(2, 46, cell.edge()));
			double d = Math.hypot(x, z);
			h = Noise.mix(BASE + 2, h, Noise.step(ARRIVAL, ARRIVAL + 30, d));
			return (int) Math.round(h);
		}

		@Override
		public int surface(int x, int z) {
			return height(x, z);
		}

		@Override
		public int biome(int x, int z) {
			return biomeAt(x, z);
		}

		/** The block that belongs at one height of a slab whose top is {@code top}. */
		BlockState layer(int x, int y, int z, int top, int biome) {
			int d = top - y;
			if (d == 0) {
				return switch (biome) {
					case 0 -> turf;
					case 1 -> pool(x, z) ? oilPool : cinder;
					case 2 -> Noise.at(seed ^ 9, x, z, 9) > 0.55 ? calcite : turf;
					default -> crust;
				};
			}
			if (d <= 3) {
				return biome == 1 ? cinder : biome == 3 ? crust : loam;
			}
			BlockState o = ore(x, y, z, biome);
			return o != null ? o : tuff;
		}

		boolean isOre(BlockState s) {
			return s == wick || s == silver || s == glass || s == dust;
		}

		@Nullable BlockState ore(int x, int y, int z, int biome) {
			double u = Noise.unit(Noise.hash(seed ^ 31, x, y, z));
			double p0 = 0.035, p1 = biome == 1 ? 0.05 : 0.012, p2 = biome == 2 ? 0.045 : 0.006, p3 = biome == 3 ? 0.04 : 0.004;
			if (u < p0) {
				return wick;
			}
			if (u < p0 + p1) {
				return silver;
			}
			if (u < p0 + p1 + p2) {
				return glass;
			}
			return u < p0 + p1 + p2 + p3 ? dust : null;
		}

		/** What stands on a column of ground, from the block over the top upward, or null for bare ground. */
		BlockState[] feature(int x, int z, int biome) {
			if (Math.hypot(x, z) < ARRIVAL + 4) {
				return null;
			}
			double r = Noise.unit(Noise.hash(seed ^ 77, x, z));
			int n = 3 + (int) (Noise.unit(Noise.hash(seed ^ 78, x, z)) * 5);
			switch (biome) {
				case 0 -> {
					if (r < 0.010) {
						return new BlockState[] {b("candle[candles=3,lit=false]")};
					}
					if (r < 0.014) {
						return tree(n, b("stripped_birch_log[axis=y]"), b("birch_leaves[persistent=true]"));
					}
					if (r < 0.017) {
						return new BlockState[] {b("spruce_fence"), b("spruce_fence"), b("spruce_fence"), b("white_wool")};
					}
				}
				case 1 -> {
					if (r < 0.02) {
						return tree(n - 1, b("stripped_dark_oak_log[axis=y]"), null);
					}
					if (r < 0.035) {
						return new BlockState[] {b("candle[candles=1,lit=false]")};
					}
				}
				case 2 -> {
					if (r < 0.02) {
						BlockState[] spire = new BlockState[n + 2];
						for (int i = 0; i < spire.length; i++) {
							spire[i] = b(i == spire.length - 1 ? "orange_stained_glass" : "yellow_stained_glass");
						}
						return spire;
					}
					if (r < 0.04) {
						return new BlockState[] {calcite, calcite};
					}
				}
				default -> {
					if (r < 0.012) {
						return tree(n + 1, b("bone_block"), b("white_stained_glass"));
					}
					if (r < 0.03) {
						return new BlockState[] {b("white_wool"), b("white_wool")};
					}
					if (r < 0.045) {
						return new BlockState[] {b("candle[candles=2,lit=false]")};
					}
				}
			}
			return null;
		}

		private BlockState[] tree(int trunk, BlockState log, @Nullable BlockState leaves) {
			BlockState[] out = new BlockState[trunk + (leaves != null ? 2 : 0)];
			for (int i = 0; i < out.length; i++) {
				out[i] = i < trunk ? log : leaves;
			}
			return out;
		}

		@Override
		public void column(Column c) {
			if (Math.hypot(c.x, c.z) > ARRIVAL) {
				return;
			}
			int top = height(c.x, c.z), biome = biomeAt(c.x, c.z);
			for (int y = top - DEPTH; y <= top; y++) {
				BlockState s = layer(c.x, y, c.z, top, biome);
				c.set(y, isOre(s) ? tuff : s);
			}
			if (c.x == 2 && c.z == 2) {
				c.set(top + 1, wall);
				c.set(top + 2, wall);
				c.set(top + 3, lantern);
			}
		}
	}

	private static long key(int x, int z) {
		return BlockPos.asLong(x, 0, z);
	}

	/** Lays the slab of ground at one column. Returns false when something already stands there or the chunk is not loaded. */
	private static boolean form(ServerLevel level, Dark d, int x, int z, long now, Store store) {
		BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
		if (!level.hasChunkAt(at.set(x, BASE, z))) {
			return false;
		}
		int top = d.height(x, z), biome = d.biomeAt(x, z);
		if (!level.getBlockState(at.set(x, top, z)).isAir()) {
			return false;
		}
		for (int y = top; y >= top - DEPTH; y--) {
			if (!level.getBlockState(at.set(x, y, z)).isAir()) {
				continue;
			}
			BlockState s = d.layer(x, y, z, top, biome);
			if (d.isOre(s)) {
				String where = BlockPos.asLong(x, y, z) + "";
				Long was = store.spent.get(where);
				if (was != null && now - was < REGROW) {
					s = d.tuff;
				} else {
					store.spent.put(where, now);
				}
			}
			level.setBlock(at, s, Block.UPDATE_CLIENTS);
		}
		BlockState[] f = d.feature(x, z, biome);
		for (int i = 0; f != null && i < f.length; i++) {
			if (level.getBlockState(at.set(x, top + 1 + i, z)).isAir()) {
				level.setBlock(at, f[i], Block.UPDATE_CLIENTS);
			}
		}
		FORMED.put(key(x, z), new long[] {top, now});
		if (((x * 31 + z * 17) & 15) == 0) {
			level.sendParticles(ParticleTypes.END_ROD, x + 0.5, top + 1.2, z + 0.5, 1, 0.2, 0.2, 0.2, 0.01);
		}
		return true;
	}

	/** Takes the ground at a column up again, as far as it is still the ground that was laid. */
	private static void unform(ServerLevel level, Dark d, int x, int z, int top, Store store) {
		BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
		if (!level.hasChunkAt(at.set(x, top, z))) {
			return;
		}
		int biome = d.biomeAt(x, z);
		BlockState[] f = d.feature(x, z, biome);
		for (int i = 0; f != null && i < f.length; i++) {
			if (level.getBlockState(at.set(x, top + 1 + i, z)).is(f[i].getBlock())) {
				level.setBlock(at, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS);
			}
		}
		for (int y = top; y >= top - DEPTH; y--) {
			BlockState now = level.getBlockState(at.set(x, y, z));
			if (now.isAir()) {
				continue;
			}
			BlockState expect = d.layer(x, y, z, top, biome);
			if (now.is(expect.getBlock()) || top - y > 3 && now.is(d.tuff.getBlock())) {
				if (expect != d.tuff && now.is(expect.getBlock())) {
					store.spent.remove(BlockPos.asLong(x, y, z) + "");
				}
				level.setBlock(at, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS);
			}
		}
		if (((x * 31 + z * 17) & 7) == 0) {
			level.sendParticles(ParticleTypes.ASH, x + 0.5, top + 0.8, z + 0.5, 3, 0.3, 0.3, 0.3, 0.01);
		}
	}

	private static boolean kept(Store store, int x, int z) {
		if (Math.hypot(x, z) <= ARRIVAL + 1) {
			return true;
		}
		for (Hung h : store.lamps) {
			if (h.settled && Math.abs(h.x - x) <= HELD && Math.abs(h.z - z) <= HELD && Math.hypot(h.x - x, h.z - z) <= HELD) {
				return true;
			}
		}
		return false;
	}

	// what the dark does and what the light does

	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		Dark d = dark;
		if (d == null) {
			return;
		}
		home = level;
		long now = level.getGameTime();
		UUID id = player.getUUID();
		int radius = radiusOf(player, now);
		CARRY.put(id, new double[] {player.getX(), player.getY() + 1.4, player.getZ(), radius, now});
		sweep(level, d, now);
		if (!player.getAbilities().flying && !player.isSpectator() && (player.getY() < d.height(player.getBlockX(), player.getBlockZ()) - 22 || player.getY() < level.getMinY() + 8)) {
			rescue(player, level, d);
			return;
		}
		oddities(player, level, radius, now);
	}

	/** How far this person's own light reaches, which is how far the ground forms round them. */
	private static int radiusOf(ServerPlayer player, long now) {
		UUID id = player.getUUID();
		Long snuffed = SNUFFED.get(id);
		if (snuffed != null && snuffed > now) {
			return 0;
		}
		int radius = 0;
		for (ItemStack stack : new ItemStack[] {player.getMainHandItem(), player.getOffhandItem()}) {
			if (stack.isEmpty()) {
				continue;
			}
			String item = CustomItems.idOf(stack);
			if (item != null && (item.endsWith("lamplit_hand_lamp") || item.endsWith("lamplit_mantle_staff"))) {
				radius = Math.max(radius, HAND);
			} else if (stack.getItem() instanceof BlockItem block && block.getBlock().defaultBlockState().getLightEmission() >= 7) {
				radius = Math.max(radius, VANILLA);
			}
		}
		String head = CustomItems.idOf(player.getItemBySlot(EquipmentSlot.HEAD));
		if (head != null && head.endsWith("lamplit_lamplighter_helmet")) {
			radius = Math.max(radius, HEAD);
		}
		if (Gear.setForm(player, SET) > 0) {
			radius = Math.max(radius, FULL);
		}
		Long bonus = BRIGHT.get(id);
		if (radius > 0 && bonus != null && bonus > now) {
			radius += 6;
		}
		return Math.min(radius, 24);
	}

	private static boolean carrying(ServerPlayer player) {
		double[] c = CARRY.get(player.getUUID());
		return c != null && c[3] > 0 && player.level().getGameTime() - (long) c[4] < 60;
	}

	private static void snuff(ServerPlayer player, int ticks) {
		SNUFFED.put(player.getUUID(), player.level().getGameTime() + ticks);
		CARRY.remove(player.getUUID());
		Txt.actionBar(player, "&7Your light is out.");
		Acts.sound(player, "block.fire.extinguish", 1.0, 0.8);
	}

	private static void pulse(ServerLevel level, Vec3 at, double radius, double seconds) {
		PULSES.add(new double[] {at.x, at.y, at.z, radius, level.getGameTime() + seconds * 20});
	}

	/** Once a second: lamps burn down, ground is laid round every light and taken up where there is none. */
	private static void sweep(ServerLevel level, Dark d, long now) {
		if (now - swept < 15) {
			return;
		}
		swept = now;
		Store store = STORE.get();
		upkeep(level, store, now);
		List<double[]> lights = new ArrayList<>();
		CARRY.values().removeIf(c -> now - (long) c[4] > 100);
		for (double[] c : CARRY.values()) {
			if (c[3] > 0) {
				lights.add(new double[] {c[0], c[2], c[3]});
			}
		}
		for (Hung h : store.lamps) {
			if (h.burning) {
				lights.add(new double[] {h.x, h.z, HELD});
			}
		}
		PULSES.removeIf(p -> p[4] < now);
		for (double[] p : PULSES) {
			lights.add(new double[] {p[0], p[2], p[3]});
		}
		int[] budget = {BUDGET};
		for (double[] light : lights) {
			int cx = (int) Math.floor(light[0]), cz = (int) Math.floor(light[1]), r2 = (int) (light[2] * light[2]);
			for (int[] o : OFFSETS) {
				if (o[0] * o[0] + o[1] * o[1] > r2) {
					break;
				}
				long k = key(cx + o[0], cz + o[1]);
				long[] there = FORMED.get(k);
				if (there != null) {
					there[1] = now;
				} else if (budget[0] > 0 && form(level, d, cx + o[0], cz + o[1], now, store)) {
					budget[0]--;
				}
			}
		}
		fade(level, d, store, now);
		STORE.markDirty();
	}

	private static void fade(ServerLevel level, Dark d, Store store, long now) {
		List<Map.Entry<Long, long[]>> old = new ArrayList<>();
		for (Map.Entry<Long, long[]> e : FORMED.entrySet()) {
			if (now - e.getValue()[1] > FADE) {
				old.add(e);
			}
		}
		int budget = 150;
		for (Map.Entry<Long, long[]> e : old) {
			if (budget <= 0) {
				break;
			}
			int x = BlockPos.getX(e.getKey()), z = BlockPos.getZ(e.getKey());
			int top = (int) e.getValue()[0];
			if (kept(store, x, z)) {
				FORMED.remove(e.getKey());
				continue;
			}
			boolean stood = false;
			for (ServerPlayer p : level.players()) {
				if (Math.abs(p.getX() - x - 0.5) < 3 && Math.abs(p.getZ() - z - 0.5) < 3 && Math.abs(p.getY() - top) < 8) {
					stood = true;
					break;
				}
			}
			if (stood) {
				continue;
			}
			unform(level, d, x, z, top, store);
			FORMED.remove(e.getKey());
			budget--;
		}
	}

	/** Lamps run out of oil, settle their ground, go out when left alone and are forgotten when something takes them down. */
	private static void upkeep(ServerLevel level, Store store, long now) {
		List<Hung> gone = new ArrayList<>();
		for (Hung h : store.lamps) {
			BlockPos at = new BlockPos(h.x, h.y, h.z);
			if (!level.hasChunkAt(at)) {
				continue;
			}
			BlockState state = level.getBlockState(at);
			if (!state.is(Blocks.LANTERN) && !state.is(Blocks.CANDLE)) {
				gone.add(h);
				continue;
			}
			if (h.burning && !h.settled && now - h.born >= STAY) {
				h.settled = true;
				for (ServerPlayer p : level.players()) {
					if (p.distanceToSqr(h.x, h.y, h.z) < 900) {
						Txt.actionBar(p, "&7The ground round the lamp has set. It will stay.");
						Acts.sound(p, "block.amethyst_block.chime", 0.8, 0.7);
					}
				}
			}
			boolean alone = true;
			for (ServerPlayer p : level.players()) {
				if (p.distanceToSqr(h.x, h.y, h.z) < 2500) {
					alone = false;
					break;
				}
			}
			if (h.burning && (now >= h.out || h.settled && alone)) {
				h.burning = false;
				level.setBlock(at, Blk.of("candle[candles=1,lit=false]"), Block.UPDATE_CLIENTS);
				level.sendParticles(ParticleTypes.SMOKE, h.x + 0.5, h.y + 0.6, h.z + 0.5, 6, 0.1, 0.2, 0.1, 0.01);
			}
		}
		store.lamps.removeAll(gone);
		int burning = 0;
		Hung oldest = null;
		for (Hung h : store.lamps) {
			if (h.burning) {
				burning++;
				if (oldest == null || h.born < oldest.born) {
					oldest = h;
				}
			}
		}
		if (burning > MAX_LAMPS && oldest != null) {
			oldest.out = now;
		}
	}

	/** Hangs a new lamp on the ground in front of the person, or trims and lights again one that is near. */
	private static void hang(ServerPlayer player) {
		ServerLevel level = player.level();
		Store store = STORE.get();
		long now = level.getGameTime();
		long oil = OIL;
		Long oiled = OILED.get(player.getUUID());
		if (oiled != null && oiled > now) {
			oil = oil * 3 / 2;
		}
		if (Gear.setForm(player, SET) > 0) {
			oil *= 2;
		}
		BlockPos feet = player.blockPosition();
		for (Hung h : store.lamps) {
			if (Math.abs(h.x - feet.getX()) <= 4 && Math.abs(h.z - feet.getZ()) <= 4 && Math.abs(h.y - feet.getY()) <= 5) {
				h.out = now + oil;
				h.burning = true;
				level.setBlock(new BlockPos(h.x, h.y, h.z), Blk.of("lantern"), Block.UPDATE_CLIENTS);
				Txt.actionBar(player, "&7You trim the wick and light it again.");
				Acts.sound(player, "block.lantern.place", 1.0, 1.1);
				STORE.markDirty();
				return;
			}
		}
		BlockPos pos = feet.relative(player.getDirection());
		boolean room = level.getBlockState(pos).isAir() && level.getBlockState(pos.above()).isAir() && level.getBlockState(pos.above(2)).isAir();
		if (!room || level.getBlockState(pos.below()).isAir()) {
			Txt.actionBar(player, "&7There is nothing there to hang it on.");
			return;
		}
		level.setBlock(pos, Blk.of("stone_brick_wall"), Block.UPDATE_CLIENTS);
		level.setBlock(pos.above(), Blk.of("stone_brick_wall"), Block.UPDATE_CLIENTS);
		level.setBlock(pos.above(2), Blk.of("lantern"), Block.UPDATE_CLIENTS);
		Hung h = new Hung();
		h.x = pos.getX();
		h.y = pos.getY() + 2;
		h.z = pos.getZ();
		h.born = now;
		h.out = now + oil;
		store.lamps.add(h);
		STORE.markDirty();
		Txt.actionBar(player, "&7The lamp is hung. The ground round it will hold while it burns.");
		Acts.sound(player, "block.lantern.place", 1.0, 0.8);
		Sfx.burst(level, Vec3.atCenterOf(pos.above(2)), ParticleTypes.END_ROD, 10, 0.1);
	}

	/** Back to the nearest lamp that holds ground, or to the way in. */
	private static void rescue(ServerPlayer player, ServerLevel level, Dark d) {
		Store store = STORE.get();
		Hung best = null;
		double far = Double.MAX_VALUE;
		for (Hung h : store.lamps) {
			double dist = player.distanceToSqr(h.x, player.getY(), h.z);
			if ((h.burning || h.settled) && dist < far) {
				far = dist;
				best = h;
			}
		}
		int x = best != null ? best.x + 1 : 1, z = best != null ? best.z : 1;
		BlockPos spot = new BlockPos(x, d.height(x, z) + 1, z);
		level.getChunk(spot.getX() >> 4, spot.getZ() >> 4);
		player.teleportTo(level, spot.getX() + 0.5, spot.getY(), spot.getZ() + 0.5, Set.of(), player.getYRot(), player.getXRot(), true);
		player.resetFallDistance();
		Acts.effect(player, MobEffects.SLOW_FALLING, 3, 0);
		Txt.actionBar(player, "&7You come to in the light of a lamp. It does not say how far you fell.");
		Acts.sound(player, "block.amethyst_block.chime", 1.0, 0.7);
		Sfx.burst(level, player.position().add(0, 1, 0), ParticleTypes.END_ROD, 16, 0.15);
	}

	/** Small wrong things that nobody says anything about. */
	private static void oddities(ServerPlayer player, ServerLevel level, int radius, long now) {
		if (radius <= 0) {
			return;
		}
		if (level.getRandom().nextInt(420) == 0) {
			face(player, level);
		}
		Long running = WANDER.get(player.getUUID());
		if ((running == null || running < now) && level.getRandom().nextInt(650) == 0) {
			wander(player, level, now);
		}
	}

	/** Your lamp lights a face for one frame: three blocks of pale and two of dark just beyond the edge of the light, gone again at once. */
	private static void face(ServerPlayer player, ServerLevel level) {
		Vec3 look = player.getLookAngle();
		boolean across = Math.abs(look.x) > Math.abs(look.z);
		Vec3 at = player.getEyePosition().add(look.x * 7, 0, look.z * 7);
		BlockPos c = BlockPos.containing(at.x, Math.floor(at.y), at.z);
		BlockState pale = Blk.of("white_concrete"), black = Blk.of("black_concrete");
		BlockPos[] spots = new BlockPos[9];
		BlockState[] states = new BlockState[9];
		for (int row = 0; row < 3; row++) {
			for (int col = 0; col < 3; col++) {
				int i = row * 3 + col;
				spots[i] = across ? c.offset(0, 1 - row, col - 1) : c.offset(col - 1, 1 - row, 0);
				boolean dark = row == 0 && col != 1 || row == 2 && col == 1;
				states[i] = dark ? black : pale;
				if (!level.hasChunkAt(spots[i]) || !level.getBlockState(spots[i]).isAir()) {
					return;
				}
			}
		}
		for (int i = 0; i < 9; i++) {
			level.setBlock(spots[i], states[i], Block.UPDATE_CLIENTS);
		}
		Tasks.later(3, () -> {
			for (BlockPos spot : spots) {
				if (!level.getBlockState(spot).isAir()) {
					level.setBlock(spot, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS);
				}
			}
		});
	}

	/** Far off a second lamp is moving. It goes out when you crouch and call to it, and fades by itself if you do not. */
	private static void wander(ServerPlayer player, ServerLevel level, long now) {
		double angle = level.getRandom().nextDouble() * Math.PI * 2, far = 30 + level.getRandom().nextDouble() * 12;
		Vec3[] where = {new Vec3(player.getX() + Math.cos(angle) * far, player.getY() + 1.2, player.getZ() + Math.sin(angle) * far)};
		double heading = angle + Math.PI / 2;
		int[] age = {0};
		Tasks.Handle[] box = new Tasks.Handle[1];
		WANDER.put(player.getUUID(), now + 400);
		box[0] = Tasks.every(4, () -> {
			age[0]++;
			where[0] = where[0].add(Math.cos(heading) * 0.7, 0, Math.sin(heading) * 0.7);
			Vec3 to = where[0].subtract(player.getEyePosition()).normalize();
			if (!player.isAlive() || player.level() != level || age[0] > 70) {
				box[0].cancel();
				return;
			}
			if (player.isShiftKeyDown() && to.dot(player.getLookAngle()) > 0.85) {
				Sfx.burst(level, where[0], ParticleTypes.SMOKE, 8, 0.05);
				Acts.sound(level, where[0], "block.fire.extinguish", 0.7, 0.9);
				box[0].cancel();
				return;
			}
			level.sendParticles(ParticleTypes.SMALL_FLAME, where[0].x, where[0].y, where[0].z, 2, 0.05, 0.05, 0.05, 0.0);
			level.sendParticles(ParticleTypes.END_ROD, where[0].x, where[0].y + 0.1, where[0].z, 1, 0.03, 0.03, 0.03, 0.0);
		});
	}

	/** Light blocks that follow whatever is carried, so the ground that forms is lit as well. */
	private static void tickLights() {
		ServerLevel level = home;
		if (level == null || dark == null) {
			return;
		}
		long now = level.getGameTime();
		for (ServerPlayer player : level.players()) {
			UUID id = player.getUUID();
			double[] c = CARRY.get(id);
			int radius = c != null && now - (long) c[4] < 60 ? (int) c[3] : 0;
			if (radius <= 0 || !player.isAlive()) {
				clearBulb(id, level);
				continue;
			}
			BlockPos eye = BlockPos.containing(player.getX(), player.getY() + 1.6, player.getZ());
			if (eye.equals(BULB.get(id))) {
				continue;
			}
			if (level.getBlockState(eye).isAir()) {
				clearBulb(id, level);
				level.setBlock(eye, Blk.of("light[level=" + Math.min(15, 5 + radius) + "]"), Block.UPDATE_CLIENTS);
				BULB.put(id, eye);
			}
		}
		for (UUID id : new ArrayList<>(BULB.keySet())) {
			if (level.getPlayerByUUID(id) == null) {
				clearBulb(id, level);
			}
		}
		for (double[] p : PULSES) {
			BlockPos spot = BlockPos.containing(p[0], p[1], p[2]);
			if (!BULBS.containsKey(spot) && level.hasChunkAt(spot) && level.getBlockState(spot).isAir()) {
				level.setBlock(spot, Blk.of("light[level=13]"), Block.UPDATE_CLIENTS);
				BULBS.put(spot, (long) p[4]);
			}
		}
		BULBS.entrySet().removeIf(e -> {
			if (e.getValue() >= now) {
				return false;
			}
			if (level.hasChunkAt(e.getKey()) && level.getBlockState(e.getKey()).is(Blocks.LIGHT)) {
				level.setBlock(e.getKey(), Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS);
			}
			return true;
		});
	}

	private static void clearBulb(UUID id, ServerLevel level) {
		BlockPos old = BULB.remove(id);
		if (old != null && level.hasChunkAt(old) && level.getBlockState(old).is(Blocks.LIGHT)) {
			level.setBlock(old, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS);
		}
	}

	// content

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		if (!ticking) {
			ticking = true;
			ServerLifecycleEvents.SERVER_STARTED.register(server -> Tasks.every(4, Lamplit::tickLights));
		}
		kit.block("lamplit_turf", "Lit Turf", 0.8, 0, "Grass that is only grass where a light has been. It is cool and a little damp and it has nowhere to be.");
		kit.block("lamplit_loam", "Lamp Loam", 0.7, 0, "Dark soil with a smell of lamp oil in it. Nothing has ever been planted in it and it does not seem to mind.");
		kit.block("lamplit_cinder", "Cinder Bed", 1.0, 1, "Burnt peat with the last red of the fire still in the cracks. It was a marsh once. It remembers being lit.");
		kit.block("lamplit_scalecrust", "Scalecrust", 0.9, 0, "A crust of pale wing scales packed hard. Walking on it is quiet and leaves a powder on the boots.");
		kit.ore("lamplit_wickstone", "Wickstone", 0, 40, 130, 4, Items.COAL, "Stone that burns slowly from the inside. It was a wick long before there was a lamp.");
		kit.ore("lamplit_oilsilver", "Oilsilver", 1, 40, 130, 0, Items.IRON_NUGGET, "Silver that is wet to the touch and leaves a dark ring on whatever it rests on.");
		kit.ore("lamplit_mantleglass", "Mantleglass", 2, 40, 130, 7, Items.GLOWSTONE_DUST, "Glass spun so thin that it glows when it warms. It cracks if you hold it too hard.");
		kit.ore("lamplit_mothdust", "Mothdust", 3, 40, 130, 2, Items.BONE_MEAL, "Fine powder from a very large wing. It will not blow away. It prefers to be near a light.");
		kit.part("lamplit_wing_scale", "Wing Scale", Items.PHANTOM_MEMBRANE, "One scale off the wing of the Moth. It is the size of a hand and still warm from the lamp.");

		kit.armour(SET, "Lamplighter", new String[] {"Lantern Head", "Scale Coat", "Hung Breeches", "Soft Boots"}, 0xE8D8A0, 1.0,
				"A glass lantern for a head with a flame standing in it. The coat is of wing scales laid like slates and the hook at the hip is for hanging a lamp on.", HEALTH, 40, INTELLIGENCE, 30)
			.two("Scales. +40 Intelligence and +20 Health.", INTELLIGENCE, 40, HEALTH, 20)
			.four("Hip Hook: with the whole set worn the ground lights eleven blocks round you with nothing in your hands and a lamp you hang burns twice as long. Scales fall as you walk: every four seconds enemies within four blocks are slowed for two seconds.", STRENGTH, 40)
			.always(player -> {
				if (Acts.every(player, "lamplit_scales", 4)) {
					Gear.nearby(player.level(), player.position(), 4, Gear.enemies(player)).forEach(each -> Acts.effect(each, MobEffects.SLOWNESS, 2, 0));
					Sfx.burst(player.level(), player.position().add(0, 1.2, 0), ParticleTypes.WHITE_ASH, 6, 0.1);
				}
			})
			.on(0, Kit.sneak("Flare", 50, 25, "A flash from the lantern. Enemies within six blocks are cut for 160 and blinded for two seconds and the ground lights eighteen blocks round you for six seconds.", player -> {
				ServerLevel level = player.level();
				Vec3 at = player.position();
				Gear.nearby(level, at, 6, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 160);
					Acts.effect(each, MobEffects.BLINDNESS, 2, 0);
				});
				pulse(level, at.add(0, 1, 0), 18, 6);
				Sfx.circle(level, at.add(0, 0.5, 0), 6, ParticleTypes.END_ROD, 40);
				Acts.sound(player, "block.beacon.activate", 1.2, 1.6);
			}))
			.on(1, Kit.onHurt("Shed Scales", 12, "With the whole set worn a hit sheds the scales in a cloud. The attacker is blinded for two seconds and you mend 2% of your health.", (player, attacker) -> {
				if (Gear.setForm(player, SET) <= 0) {
					return;
				}
				if (attacker != null) {
					Acts.effect(attacker, MobEffects.BLINDNESS, 2, 0);
				}
				Acts.heal(player, 0.02);
				Sfx.burst(player.level(), player.position().add(0, 1.2, 0), ParticleTypes.WHITE_ASH, 30, 0.3);
				Acts.sound(player, "block.wool.break", 1.2, 1.2);
			})).winged().make();

		kit.gear("lamplit_long_wick", "Long Wick", ItemKind.SWORD, true, "A braided wick as long as an arm in a brass burner collar. It has been lit so long that it has forgotten how to stop.",
			List.of(Kit.click("Wick Burn", 55, 9, "A cone of flame eight blocks long cuts everything in it for 250. The ground it crosses is lit for ten seconds.", player -> {
				ServerLevel level = player.level();
				Vec3 at = player.position(), look = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				Gear.nearby(level, at, 8, Gear.enemies(player)).stream().filter(each -> each.position().subtract(at).normalize().dot(look) > 0.3).forEach(each -> act.strike(player, each, 250));
				pulse(level, at.add(look.scale(4)), 6, 10);
				Sfx.burst(level, at.add(look.scale(3)).add(0, 1, 0), ParticleTypes.FLAME, 24, 0.2);
				Acts.sound(player, "item.firecharge.use", 1.2, 0.9);
			})), DAMAGE, 205, STRENGTH, 80, CRIT_DAMAGE, 45, SPEED, 8);
		kit.gear("lamplit_wick_knife", "Wick Knife", ItemKind.DAGGER, false, "A trimming knife with a snuffer cup for a guard. It was kept on a belt and used on lamps.",
			List.of(Kit.onHit("Snuff Out", 0, "Every fourth hit snuffs the target. It is cut for 260 and blinded for three seconds. Each hit slows it for two seconds.", (player, target) -> {
				Acts.effect(target, MobEffects.SLOWNESS, 2, 0);
				int n = SNUFFS.merge(player.getUUID(), 1, Integer::sum);
				if (n >= 4) {
					SNUFFS.put(player.getUUID(), 0);
					act.strike(player, target, 260);
					Acts.effect(target, MobEffects.BLINDNESS, 3, 0);
					Sfx.burst(player.level(), target.position().add(0, 1, 0), ParticleTypes.SMOKE, 14, 0.05);
					Acts.sound(player, "block.fire.extinguish", 1.2, 1.2);
				}
			})), DAMAGE, 150, STRENGTH, 70, CRIT_CHANCE, 20, CRIT_DAMAGE, 60, SPEED, 12);
		kit.gear("lamplit_hanging_hook", "Hanging Hook", ItemKind.AXE, false, "A lamplighter's pole with a J of iron at the head. It is for hooking a lamp that is too high. It hooks other things as well.",
			List.of(Kit.click("Haul", 50, 10, "Hauls every enemy within nine blocks in to arm's reach and cuts each for 200.", player -> {
				ServerLevel level = player.level();
				Vec3 at = player.position();
				Gear.nearby(level, at, 9, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 200);
					if (!Gear.resistsControl(each)) {
						Vec3 in = at.subtract(each.position()).normalize();
						each.setDeltaMovement(in.x * 1.5, 0.3, in.z * 1.5);
						each.needsSync = true;
					}
				});
				Sfx.circle(level, at.add(0, 0.5, 0), 9, ParticleTypes.ENCHANT, 50);
				Acts.sound(player, "block.chain.hit", 1.4, 0.7);
			})), DAMAGE, 215, STRENGTH, 95, DEFENSE, 15);
		kit.gear("lamplit_mantle_staff", "Mantle Staff", ItemKind.STAFF, false, "A gas lamp on a pole. The mantle is white and it glows like a held breath.",
			List.of(Kit.click("Burn Bright", 65, 12, "A beam sixteen blocks long cuts everything on it for 240. For eight seconds the ground lights six blocks further round you.", player -> {
				act.lance(player, 0xFFD870, 16, 1.2, 240);
				BRIGHT.put(player.getUUID(), player.level().getGameTime() + 160);
				Acts.sound(player, "block.beacon.power_select", 1.2, 1.4);
			})), DAMAGE, 84, INTELLIGENCE, 224);
		kit.gear("lamplit_bullseye_bow", "Bullseye Bow", ItemKind.BOW, false, "A bow with a lamp shutter in the grip. It was for lighting a target before it was shot.",
			List.of(Kit.swing("Bullseye", 35, 14, "Sends a shutter of light to where you look. A pool of light seven blocks across stays for twelve seconds. Enemies in it are cut for 150 and blinded for two seconds.", player -> {
				ServerLevel level = player.level();
				Vec3 at = Acts.aim(player, 40);
				pulse(level, at.add(0, 1, 0), 7, 12);
				Gear.nearby(level, at, 5, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 150);
					Acts.effect(each, MobEffects.BLINDNESS, 2, 0);
				});
				Sfx.circle(level, at.add(0, 0.3, 0), 5, ParticleTypes.END_ROD, 40);
				Acts.sound(player, "block.beacon.activate", 1.0, 1.8);
			})), DAMAGE, 178, STRENGTH, 85, CRIT_CHANCE, 15, SPEED, 10);

		kit.tool(ItemKind.PICKAXE, "lamplit_snuff_pick", "Snuff Pick", "A pick for mining in the dark. It is heavy at the head and quiet.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "lamplit_trimmer", "Trimmer", "A broad axe for the white trees. It takes the trunk and leaves the light.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "lamplit_oil_spade", "Oil Spade", "A scoop for the marsh. What it lifts is black and keeps a shine.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "lamplit_tinder_hoe", "Tinder Hoe", "A long blade for cutting wick grass. Nothing has ever been planted with it.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "lamplit_dipper_rod", "Dipper Rod", "A lantern for a float. What bites does so toward the light.", null, INTELLIGENCE, 20);

		kit.charm("lamplit_spare_wick", "Spare Wick", Items.STRING, "A coil of wick kept in a pocket for a lamp that needs one. It is longer than it ought to be.",
			"Lamps you hang burn half as long again.", player -> OILED.put(player.getUUID(), player.level().getGameTime() + 40), HEALTH, 30, DEFENSE, 10);
		kit.charm("lamplit_matchbook", "Matchbook", Items.FLINT, "Six matches and the strip they are struck on. They have all been struck at least once.",
			"While you carry no light you have 60 more Defense.", player -> {
				if (!carrying(player)) {
					act.buff(player, "lamplit_matchbook", 1.5, DEFENSE, 60);
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("lamplit_night_tea", "Night Tea", Items.HONEY_BOTTLE, "Black tea with a lump of sugar. It is made for people who are going to be up.", "Drink",
			"Heals 25% of your health. For 30 seconds the ground lights six blocks further round you.", 40, player -> {
				Acts.heal(player, 0.25);
				BRIGHT.put(player.getUUID(), player.level().getGameTime() + 600);
			}, "minecraft:honey_bottle", 1, "minecraft:dried_kelp", 1);
		kit.food("lamplit_candle_cake", "Candle Cake", Items.CAKE, "A small cake with a candle in it. Somebody lit the candle and then forgot whose it was.", "Eat",
			"Heals 40% of your health and gives 60 more Strength for 30 seconds.", 30, player -> {
				Acts.heal(player, 0.4);
				act.buff(player, "lamplit_candle_cake", 30, STRENGTH, 60);
			}, "minecraft:bread", 1, "minecraft:candle", 1);
		kit.odd("lamplit_hand_lamp", "Hand Lamp", Items.CLOCK, "A lamp with a ring to carry it by. Hold it and the ground forms round you. Hang it and the ground stays.",
			Kit.click("Hang Up", 30, 8, "Hangs a lamp on the ground in front of you. It holds the ground ten blocks round it for half an hour. Used near a lamp it trims the wick and lights it again. Ground held for twenty minutes stays for good.", Lamplit::hang));

		creatures(kit);
		site("lamplit_oil_store", "The Oil Store", 4, "lamplit_snuffer", "lamplit_oil_moth", "lamplit_oil_moth");
		site("lamplit_lamp_line", "The Lamp Line", 3, "lamplit_snuffer", "lamplit_snuffer", "lamplit_oil_moth");
		site("lamplit_moth_roost", "The Moth Roost", 3, "lamplit_oil_moth", "lamplit_oil_moth", "lamplit_oil_moth", "lamplit_snuffer");
		kit.loot("lamplit_oil_store", Loot.drop("minecraft:coal", 3, 8, 0.7), Loot.drop("lamplit_night_tea", 1, 3, 0.6), Loot.rare("lamplit_spare_wick", 0.02));
		kit.loot("lamplit_lamp_line", Loot.drop("minecraft:candle", 3, 9, 0.7), Loot.drop("lamplit_candle_cake", 1, 2, 0.5), Loot.rare("lamplit_matchbook", 0.02));
		kit.loot("lamplit_moth_roost", Loot.drop("minecraft:string", 4, 10, 0.7), Loot.drop("lamplit_night_tea", 1, 2, 0.4), Loot.rare("lamplit_hand_lamp", 0.015));
		kit.loot("lamplit_the_brightest", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("lamplit_candle_cake", 2, 4, 0.8));
		kit.loot("lamplit_the_lamp", Loot.drop("lamplit_hand_lamp", 1, 1, 1.0), Loot.drop("lamplit_night_tea", 2, 4, 0.8));
		kit.loot("lamplit_outside", Loot.drop("minecraft:bone_meal", 3, 8, 0.7), Loot.drop("lamplit_candle_cake", 1, 2, 0.5));
		kit.loot("lamplit_post", Loot.drop("lamplit_night_tea", 2, 4, 0.8), Loot.drop("lamplit_candle_cake", 1, 3, 0.7));
	}

	private void creatures(Kit kit) {
		snuffer = kit.creature(MobType.define("lamplit_snuffer", EntityTypes.ZOMBIE).name("Snuffer").hp(26).speed(0.85).every(50, mob -> {
			// It marks the spot where you stand and puts your light out there. Step off it.
			if (mob.getTarget() instanceof ServerPlayer player && carrying(player) && player.distanceToSqr(mob) < 196) {
				Vec3 at = player.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 3, 30, AMBER).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 3) {
						snuff(player, 140);
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.05).knockback(0));
					}
				});
				Acts.sound(mob, "block.bell.use", 1.0, 0.6);
			}
		}), Look.suit("lamplit_snuffer").withHead());
		oilMoth = kit.creature(MobType.define("lamplit_oil_moth", EntityTypes.ZOMBIE).name("Oil Moth").hp(18).speed(1.15).scale(0.8).every(80, mob -> {
			// It goes to a hung lamp and drinks. The lamp has that much less oil afterward.
			ServerLevel level = (ServerLevel) mob.level();
			Hung best = null;
			double far = 900;
			for (Hung h : STORE.get().lamps) {
				double dist = mob.distanceToSqr(h.x + 0.5, h.y, h.z + 0.5);
				if (h.burning && dist < far) {
					far = dist;
					best = h;
				}
			}
			if (best == null) {
				return;
			}
			if (far < 16) {
				best.out -= 1800;
				STORE.markDirty();
				Sfx.burst(level, mob.position().add(0, 1, 0), ParticleTypes.ASH, 8, 0.05);
			} else if (mob.getTarget() == null) {
				mob.getNavigation().moveTo(best.x + 0.5, best.y, best.z + 0.5, 1.0);
			}
		}), Look.suit("lamplit_oil_moth").withHead());
		outsider = kit.creature(MobType.define("lamplit_outsider", EntityTypes.VINDICATOR).name("Outsider").hp(46).speed(1.0).scale(1.15).every(30, mob -> {
			// It stays at the edge of a light and will not come in. Put your own light out and it does.
			if (!(mob.getTarget() instanceof ServerPlayer player) || player.distanceToSqr(mob) > 484) {
				return;
			}
			if (carrying(player)) {
				Vec3 away = mob.position().subtract(player.position()).normalize();
				mob.setDeltaMovement(away.x * 0.5, 0.05, away.z * 0.5);
				mob.needsSync = true;
			} else {
				Vec3 at = player.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 2.5, 26, 0x30303C).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 2.5) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.1).knockback(0));
					}
				});
				Vec3 in = at.subtract(mob.position()).normalize();
				mob.setDeltaMovement(in.x * 0.8, 0.1, in.z * 0.8);
				mob.needsSync = true;
			}
		}), Look.suit("lamplit_outsider").withHead());
		local(snuffer, 5);
		local(oilMoth, 6);
		hunter(outsider);
		body = kit.creature(CopyBoss.body("lamplit_moth", "The Moth", EntityTypes.ZOMBIE, 3.0), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new TheMoth(this, level, centre, participants);
	}

	/**
	 * The Moth: huge, soft and pale. It comes to the brightest light in the room and beats it out, and the floor under the light goes
	 * with it. It sheds rings of scale dust, comes in on a lane, and in the last third puts out every lamp there is.
	 */
	private static final class TheMoth extends CopyBoss {
		/** The lamps it has put out and the floor it has taken up, each with what was there. Both are put right again when the fight ends. */
		private final Map<BlockPos, BlockState> out = new HashMap<>(), up = new HashMap<>();

		TheMoth(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("lamplit_spare_wick", 0.06), rare("lamplit_matchbook", 0.06));
			basicAttack(pct(9), 1.7);
			move(beatOut(), 1.8, 14);
			move(scales(), 1.6, 12);
			move(circles("Flutter", PALE, 3.0, 11, null, target -> {
				List<Vec3> spots = round(target.position(), 4, 5, boss().getRandom().nextDouble() * 6);
				spots.add(target.position());
				return spots;
			}), 1.4, 9);
			move(lanes("Draw In", AMBER, 2.2, 13, target -> List.of(boss().position(), target.position())), 1.4, 8);
			move(blackout().fromPhase(2), 2.0, 26);
			phase(0.6, () -> {
				say("&7Small pale things come to the lamps.");
				call(oilMoth, 3, 8);
			});
			phase(0.3, () -> {
				say("&7Something with a brass head has come in with a long pole.");
				call(snuffer, 2, 9);
			});
		}

		/** The light that shines most in the room: whoever carries the biggest one, or else the one who is being fought. */
		private LivingEntity brightest(LivingEntity fallback) {
			LivingEntity best = fallback;
			double most = 0;
			for (LivingEntity each : Gear.nearby(level(), boss().position(), 36, e -> e instanceof ServerPlayer)) {
				double[] c = CARRY.get(each.getUUID());
				if (c != null && c[3] > most) {
					most = c[3];
					best = each;
				}
			}
			return best;
		}

		/** It goes to the brightest light, beats it out and takes the floor under it. Get out of the circle and keep your light away from it. */
		private Move beatOut() {
			return Move.of("Beat Out", (fight, target, windup) -> {
				LivingEntity lit = brightest(target);
				Vec3 at = lit.position();
				Telegraph mark = Telegraph.circle(level(), at, 4, windup, AMBER);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(16), 0.6, at);
					Gear.nearby(level(), at, 4, e -> e instanceof ServerPlayer).forEach(each -> snuff((ServerPlayer) each, 160));
					dropFloor(at, 4, 70);
					Acts.sound(boss(), "entity.phantom.swoop", 2, 0.7);
				});
			});
		}

		/** Three rings of scale dust go out one after the other. The dust cuts and blinds. */
		private Move scales() {
			return Move.of("Scale Storm", (fight, target, windup) -> {
				Vec3 at = boss().position();
				double[][] bands = {{2, 6}, {8, 12}, {14, 18}};
				for (int i = 0; i < bands.length; i++) {
					double in = bands[i][0], out = bands[i][1];
					Telegraph mark = Telegraph.ring(level(), at, in, out, windup + i * 14, PALE);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(13), 0.7, at);
						Gear.nearby(level(), at, out, e -> e instanceof ServerPlayer p && p.position().distanceTo(at) >= in).forEach(each -> Acts.effect(each, MobEffects.BLINDNESS, 2, 0));
						Sfx.circle(level(), at.add(0, 0.5, 0), (in + out) / 2, ParticleTypes.WHITE_ASH, 60);
						Acts.sound(boss(), "block.wool.break", 2, 0.6);
					});
				}
			});
		}

		/** Every lamp in the room goes out and every light carried goes with it. Then it comes in on each of them in turn, in the dark. */
		private Move blackout() {
			return Move.of("Blackout", (fight, target, windup) -> {
				Vec3 at = boss().position();
				BlockPos mid = BlockPos.containing(at);
				for (int x = -30; x <= 30; x++) {
					for (int z = -30; z <= 30; z++) {
						for (int y = -2; y <= 8; y++) {
							BlockPos p = mid.offset(x, y, z);
							BlockState lamp = level().getBlockState(p);
							if (lamp.is(Blocks.LANTERN)) {
								out.put(p, lamp);
								level().setBlock(p, snuffed(), Block.UPDATE_CLIENTS);
							}
						}
					}
				}
				Gear.nearby(level(), at, 40, e -> e instanceof ServerPlayer).forEach(each -> snuff((ServerPlayer) each, 200));
				Tasks.later(200, this::light);
				Acts.sound(boss(), "entity.phantom.swoop", 3, 0.5);
				List<Vec3> spots = everyone();
				for (int i = 0; i < spots.size(); i++) {
					Vec3 spot = spots.get(i);
					Telegraph mark = Telegraph.circle(level(), spot, 2.5, windup + 40 + i * 20, 0x30303C);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(24), 0.8, spot);
						Acts.sound(boss(), "entity.generic.explode", 1.2, 1.5);
					});
				}
			});
		}

		private static BlockState snuffed() {
			return Blk.of("candle[candles=3,lit=false]");
		}

		/** Lights every lamp again that still stands where it went out. The land may have faded under one of them, and that one goes with it. */
		private void light() {
			out.forEach((p, lamp) -> {
				if (level().getBlockState(p) == snuffed()) {
					level().setBlock(p, lamp.canSurvive(level(), p) ? lamp : Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS);
				}
			});
			out.clear();
		}

		/** Takes up the floor under a circle for a moment and puts it back. Anybody who falls through is set down at the edge, hurt. */
		private void dropFloor(Vec3 at, int radius, int ticks) {
			int floor = (int) Math.floor(boss().getY()) - 1;
			BlockPos mid = BlockPos.containing(at.x, floor, at.z);
			for (int x = -radius; x <= radius; x++) {
				for (int z = -radius; z <= radius; z++) {
					if (x * x + z * z > radius * radius) {
						continue;
					}
					BlockPos p = mid.offset(x, 0, z);
					BlockState state = level().getBlockState(p);
					if (!state.isAir() && state.getFluidState().isEmpty()) {
						up.put(p, state);
						level().setBlock(p, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS);
					}
				}
			}
			Sfx.circle(level(), at.add(0, 0.3, 0), radius, ParticleTypes.ASH, 40);
			Tasks.Handle catcher = Tasks.every(3, () -> Gear.nearby(level(), at, radius + 5, e -> e instanceof ServerPlayer && e.getY() < floor - 1).forEach(each -> {
				ServerPlayer p = (ServerPlayer) each;
				Vec3 edge = at.add(radius + 2, 0, 0);
				p.teleportTo(level(), edge.x, floor + 1, edge.z, Set.of(), p.getYRot(), p.getXRot(), true);
				p.resetFallDistance();
				Damage.deal(p, boss(), Hit.mob(Vitals.maxHp(p) * 0.06).knockback(0));
				Txt.actionBar(p, "&7The dark gives you back.");
			}));
			Tasks.later(ticks, () -> {
				layFloor();
				catcher.cancel();
			});
		}

		private void layFloor() {
			up.forEach((p, state) -> level().setBlock(p, state, Block.UPDATE_CLIENTS));
			up.clear();
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState fur = Blk.of("white_wool"), grey = Blk.of("light_gray_wool"), dark = Blk.of("black_concrete"), eye = Blk.of("orange_concrete"), glow = Blk.of("yellow_concrete"),
				brass = Blk.of("cut_copper");
			Body moth = Body.on(boss())
				.block(fur, 0, 2.4, 0, 1.8f, 3.6f, 1.8f).block(grey, 0, 2.4, 0.82, 1.9f, 3.4f, 0.2f).block(fur, 0, 4.9, 0.7, 1.5f, 1.5f, 1.5f)
				.block(dark, -0.4, 5.0, 1.45, 0.35f, 0.35f, 0.1f).block(dark, 0.4, 5.0, 1.45, 0.35f, 0.35f, 0.1f).block(glow, 0, 4.6, 1.45, 0.3f, 0.3f, 0.1f)
				.block(fur, -0.5, 6.1, 0.5, 0.2f, 1.6f, 0.2f).block(fur, 0.5, 6.1, 0.5, 0.2f, 1.6f, 0.2f)
				.block(fur, -3.4, 4.2, -0.3, 4.8f, 4.6f, 0.25f).block(fur, 3.4, 4.2, -0.3, 4.8f, 4.6f, 0.25f)
				.block(grey, -3.0, 2.0, -0.3, 4.2f, 2.8f, 0.25f).block(grey, 3.0, 2.0, -0.3, 4.2f, 2.8f, 0.25f)
				.block(dark, -4.4, 4.6, -0.15, 1.4f, 1.4f, 0.1f).block(eye, -4.4, 4.6, -0.1, 0.8f, 0.8f, 0.1f)
				.block(dark, 4.4, 4.6, -0.15, 1.4f, 1.4f, 0.1f).block(eye, 4.4, 4.6, -0.1, 0.8f, 0.8f, 0.1f)
				.block(brass, 0, 0.4, 0, 1.4f, 0.4f, 1.4f).block(glow, 0, 0.9, 0, 0.8f, 0.8f, 0.8f);
			moth.start();
			onCleanup(moth::stop);
			onCleanup(this::light);
			onCleanup(this::layFloor);
		}
	}
}
