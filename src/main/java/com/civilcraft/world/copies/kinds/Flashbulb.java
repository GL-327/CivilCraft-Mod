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
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy E4, Flashbulb. Subject: the flash that took the photograph in D4. One camera flash, held. The ground is white and soft and
 * the shadows thrown across it are black and solid, all running away from the point the flash went off. Every five minutes it
 * charges with a rising whine and fires again: the shadows jump to new places, fresh ore shows in each new shadow and what was
 * left out in the white comes back bleached. The one thing only this copy does is to be somewhere that is firm for a while.
 */
public final class Flashbulb extends Copy {
	private static final String[] PARTS = {"glare_flats", "caster_field", "bloom_rings", "umbra_pits"};
	private static final String[] ORES = {"flashbulb_popglass", "flashbulb_shadowslate", "flashbulb_glaresilver", "flashbulb_redeye_garnet"};
	private static final String SET = "flashbulb_shade";
	/** A flash every five minutes. The whine takes the last twelve seconds. */
	private static final int PERIOD = 6000;
	private static final int WHINE = 240;
	private static final int RED = 0xE0201C;
	private static final int WHITE = 0xFFFFFF;
	private static final int SHADE = 0x14141C;
	private static final Map<Long, Integer> LAID = new HashMap<>();
	private static final Map<Long, Long> HOLES = new HashMap<>();
	private static final List<Temp> TEMPS = new ArrayList<>();
	private static Glare land;
	private static Acts acts;
	private static MobType cutout;
	private static MobType popper;
	private static MobType body;

	/** A block put down for a while: a posed figure, a shadow that falls the wrong way. */
	private record Temp(long pos, BlockState put, long until) {
	}

	public Flashbulb() {
		super(Letter.E, 4, "Flashbulb", 0xF4F2EC);
	}

	@Override
	public String subject() {
		return "the flash that took the photograph in D-4, one exposure";
	}

	@Override
	public String subjectPlace() {
		return "flashbulb_the_flash";
	}

	@Override
	public String thinPointPlace() {
		return "flashbulb_posed_hole";
	}

	@Override
	public String postPlace() {
		return "flashbulb_post";
	}

	@Override
	public String arrival() {
		return "Reading: bright. Something went off a moment ago.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:flashbulb_glare", "cc:flashbulb_umbra", "cc:flashbulb_bleach");
	}

	@Override
	public String bossPlace() {
		return "flashbulb_red_eye_floor";
	}

	@Override
	public Land land(long seed, Ground original) {
		land = new Glare(seed);
		return land;
	}

	private static Block block(String id) {
		return Blk.of("cc:" + id).getBlock();
	}

	/** Standing on a shadow. */
	public static boolean shaded(Entity entity) {
		Block under = entity.level().getBlockState(entity.blockPosition().below()).getBlock();
		return under == block("flashbulb_umbra") || under == Blk.of("black_concrete").getBlock();
	}

	private static boolean onWhite(Entity entity) {
		return entity.level().getBlockState(entity.blockPosition().below()).getBlock() == block("flashbulb_glare");
	}

	/**
	 * Once a second for each person. The shadows are laid again round them when a flash has fired, the white gives way under their
	 * boots, a whine rises before each flash and three small things go wrong now and then and nobody says what.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		if (land == null) {
			return;
		}
		long now = level.getGameTime();
		long epoch = now / PERIOD;
		long left = PERIOD - now % PERIOD;
		tidy(level, now, epoch);
		repaint(player, level, epoch);
		boolean flat = Gear.setForm(player, SET) > 0;
		if (!flat && player.onGround() && onWhite(player)) {
			Acts.effect(player, MobEffects.SLOWNESS, 1.6, 1);
			BlockPos under = player.blockPosition().below();
			level.setBlock(under, Blk.of("air"), Block.UPDATE_CLIENTS);
			HOLES.put(under.asLong(), now + 260);
			Sfx.burst(level, player.position().add(0, 0.1, 0), ParticleTypes.WHITE_ASH, 8, 0.15);
		}
		if (left <= WHINE) {
			double rise = 1 - left / (double) WHINE;
			Acts.sound(player, "block.beacon.power_select", 0.6 + rise * 0.6, 0.5 + rise * 1.5);
		}
		if (now % PERIOD < 20 && now > 20) {
			fired(player, level, epoch, flat);
		}
		int roll = level.getRandom().nextInt(900);
		if (roll == 0) {
			// The whine starts in the quiet and never finishes.
			for (int i = 0; i < 5; i++) {
				double pitch = 0.6 + i * 0.28;
				Tasks.later(i * 10, () -> Acts.sound(player, "block.beacon.power_select", 0.8, pitch));
			}
		} else if (roll == 1 && land != null) {
			// Your own shadow, falling toward the flash.
			double[] way = land.dir(epoch);
			for (int i = 1; i <= 8; i++) {
				int x = (int) Math.floor(player.getX() - way[0] * i), z = (int) Math.floor(player.getZ() - way[1] * i);
				lay(level, new BlockPos(x, land.ground(x, z) + 1, z), Blk.of("black_carpet"), now + 200);
			}
		}
	}

	/** The flash fires: everyone is dazzled for a moment, a group may be standing posed and the shadows have already moved. */
	private void fired(ServerPlayer player, ServerLevel level, long epoch, boolean flat) {
		Sfx.burst(level, player.position().add(0, 1.5, 0), ParticleTypes.END_ROD, 60, 0.9);
		Acts.sound(player, "entity.firework_rocket.blast", 1.6, 0.6);
		Acts.sound(player, "block.beacon.deactivate", 1.4, 1.6);
		if (!flat) {
			Acts.effect(player, MobEffects.BLINDNESS, 1.2, 0);
		}
		if (level.getRandom().nextInt(3) != 0) {
			return;
		}
		// One flash: a group stands in rows facing you. By the next it is gone.
		Vec3 look = player.getLookAngle();
		double flatLen = Math.hypot(look.x, look.z);
		if (flatLen < 0.2) {
			return;
		}
		double lx = look.x / flatLen, lz = look.z / flatLen;
		boolean alongX = Math.abs(lx) > Math.abs(lz);
		int away = alongX ? (lx > 0 ? 1 : -1) : (lz > 0 ? 1 : -1);
		int px = (int) Math.floor(player.getX() + lx * 26), pz = (int) Math.floor(player.getZ() + lz * 26);
		long until = (epoch + 1) * PERIOD;
		BlockState dark = Blk.of("black_concrete"), eye = Blk.of("red_concrete");
		for (int row = 0; row < 3; row++) {
			for (int who = -1; who <= 1; who++) {
				for (int du = -1; du <= 1; du++) {
					for (int h = 0; h <= 6; h++) {
						boolean legs = h <= 1 && du != 0, torso = h >= 2 && h <= 4, head = h >= 5;
						if (!legs && !torso && !head) {
							continue;
						}
						int u = who * 4 + du, v = row * 3 * away;
						int x = alongX ? px + v : px + u, z = alongX ? pz + u : pz + v;
						BlockPos at = new BlockPos(x, land.ground(x, z) + 1 + h, z);
						lay(level, at, head && h == 5 && du != 0 ? eye : dark, until);
					}
				}
				if (who < 1) {
					for (int h = 3; h <= 4; h++) {
						int u = who * 4 + 2, v = row * 3 * away;
						int x = alongX ? px + v : px + u, z = alongX ? pz + u : pz + v;
						lay(level, new BlockPos(x, land.ground(x, z) + 1 + h, z), dark, until);
					}
				}
			}
		}
	}

	private static void lay(ServerLevel level, BlockPos at, BlockState state, long until) {
		if (level.hasChunkAt(at) && level.getBlockState(at).isAir()) {
			level.setBlock(at, state, Block.UPDATE_CLIENTS);
			TEMPS.add(new Temp(at.asLong(), state, until));
		}
	}

	/** Takes back what was put down for a while and fills the holes the white let people through. */
	private static void tidy(ServerLevel level, long now, long epoch) {
		Iterator<Temp> temps = TEMPS.iterator();
		while (temps.hasNext()) {
			Temp temp = temps.next();
			if (temp.until < now) {
				BlockPos at = BlockPos.of(temp.pos);
				if (!level.hasChunkAt(at)) {
					continue;
				}
				if (level.getBlockState(at).getBlock() == temp.put.getBlock()) {
					level.setBlock(at, Blk.of("air"), Block.UPDATE_CLIENTS);
				}
				temps.remove();
			}
		}
		Iterator<Map.Entry<Long, Long>> holes = HOLES.entrySet().iterator();
		while (holes.hasNext()) {
			Map.Entry<Long, Long> hole = holes.next();
			if (hole.getValue() < now) {
				BlockPos at = BlockPos.of(hole.getKey());
				if (!level.hasChunkAt(at)) {
					continue;
				}
				if (level.getBlockState(at).isAir()) {
					level.setBlock(at, land.shadow(at.getX(), at.getZ(), epoch) ? Blk.of("cc:flashbulb_umbra") : Blk.of("cc:flashbulb_glare"), Block.UPDATE_CLIENTS);
				}
				holes.remove();
			}
		}
	}

	/** The ground round a person is laid again for the flash that has fired since it was last laid, nearest chunks first. */
	private static void repaint(ServerPlayer player, ServerLevel level, long epoch) {
		int cx = player.blockPosition().getX() >> 4, cz = player.blockPosition().getZ() >> 4;
		List<int[]> todo = new ArrayList<>();
		for (int dx = -3; dx <= 3; dx++) {
			for (int dz = -3; dz <= 3; dz++) {
				long key = ((long) (cx + dx) << 32) ^ ((cz + dz) & 0xffffffffL);
				Integer laid = LAID.get(key);
				if ((laid != null && laid == epoch) || !level.hasChunk(cx + dx, cz + dz)) {
					continue;
				}
				if (laid == null && epoch == 0) {
					LAID.put(key, 0);
					continue;
				}
				todo.add(new int[] {dx * dx + dz * dz, cx + dx, cz + dz, laid == null ? 0 : laid});
			}
		}
		todo.sort((a, b) -> Integer.compare(a[0], b[0]));
		for (int i = 0; i < Math.min(10, todo.size()); i++) {
			int[] each = todo.get(i);
			paint(level, each[1], each[2], epoch, each[3]);
			LAID.put(((long) each[1] << 32) ^ (each[2] & 0xffffffffL), (int) epoch);
		}
	}

	/**
	 * One chunk's top layer for one flash. A column in shadow is umbra and one in the open is glare. Where a shadow is new a vein of
	 * ore shows in it. Ore left out in the white comes back as the next one along.
	 */
	private static void paint(ServerLevel level, int chunkX, int chunkZ, long epoch, long before) {
		Block glare = block("flashbulb_glare"), umbra = block("flashbulb_umbra");
		BlockState glareState = Blk.of("cc:flashbulb_glare"), umbraState = Blk.of("cc:flashbulb_umbra");
		double[] now = land.dir(epoch), then = land.dir(before);
		Block[] oreBlocks = new Block[4];
		for (int i = 0; i < 4; i++) {
			oreBlocks[i] = block(ORES[i] + "_ore");
		}
		BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
		for (int dx = 0; dx < 16; dx++) {
			for (int dz = 0; dz < 16; dz++) {
				int x = chunkX * 16 + dx, z = chunkZ * 16 + dz;
				at.set(x, land.ground(x, z), z);
				BlockState cur = level.getBlockState(at);
				int rank = -1;
				for (int i = 0; i < 4; i++) {
					if (cur.getBlock() == oreBlocks[i]) {
						rank = i;
					}
				}
				if (cur.getBlock() != glare && cur.getBlock() != umbra && rank < 0) {
					continue;
				}
				boolean shadow = land.shadow(x, z, now[0], now[1]);
				if (rank >= 0) {
					if (!shadow && rank < 3 && Noise.unit(Noise.hash(land.salt(), epoch * 31 + x, z)) < 0.45) {
						level.setBlock(at, Blk.of("cc:" + ORES[rank + 1] + "_ore"), Block.UPDATE_CLIENTS);
					}
					continue;
				}
				BlockState want = shadow ? umbraState : glareState;
				if (shadow && !land.shadow(x, z, then[0], then[1])) {
					long cell = Noise.hash(land.salt() ^ 77, epoch, (x >> 2) * 4096L + (z >> 2));
					if (Noise.unit(cell) < 0.07 && Noise.unit(Noise.hash(land.salt() ^ 78, epoch * 7 + x, z)) < 0.6) {
						double pick = Noise.unit(Noise.mix(cell));
						int which = pick < 0.6 ? 0 : pick < 0.88 ? 1 : pick < 0.97 ? 2 : 3;
						want = Blk.of("cc:" + ORES[which] + "_ore");
					}
				}
				if (cur != want) {
					level.setBlock(at, want, Block.UPDATE_CLIENTS);
				}
			}
		}
	}

	/**
	 * Four kinds of ground in cells about 240 blocks across. Flats are white and rolling. The caster field is level and crowded with
	 * the tall things that throw the shadows. Rings are bloom: ridges round a point, like the light round a lamp. Pits are plateaus
	 * cut by deep trenches with glowing bands in their walls. Every kind is laid white and the shadows are painted on top.
	 */
	private static final class Glare extends Land {
		private static final int BASE = 84;
		private static final int GRID = 36;
		private final BlockState glare = b("cc:flashbulb_glare"), umbra = b("cc:flashbulb_umbra"), bleach = b("cc:flashbulb_bleach"), halo = b("cc:flashbulb_halo"),
			bed = b("bedrock"), eye = b("red_concrete"), disc = b("cc:flashbulb_halo");
		private final Map<Long, double[]> casters = new ConcurrentHashMap<>();

		Glare(long seed) {
			super(seed);
		}

		long salt() {
			return seed ^ 0x5F1A5BL;
		}

		@Override
		public int seaLevel() {
			return 0;
		}

		private int kind(double x, double z) {
			return (int) (Noise.cell(seed ^ 1, x, z, 240).roll(1) * 4);
		}

		/** The ground before anything tall is put on it. */
		int ground(int x, int z) {
			Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 240);
			int kind = (int) (cell.roll(1) * 4);
			double blend = Noise.step(2, 46, cell.edge());
			double own;
			switch (kind) {
				case 0 -> own = BASE + 6 + 7 * Noise.layers(seed ^ 11, x, z, 90, 3) + 2 * Noise.at(seed ^ 12, x, z, 14);
				case 1 -> own = BASE + 4 + 3 * Noise.at(seed ^ 13, x, z, 40);
				case 2 -> {
					Noise.Cell ring = Noise.cell(seed ^ 14, x, z, 170);
					double d = ring.distance(), r = 80 + ring.roll(2) * 30, fall = d < r ? 1 - d / r : 0, wave = Math.max(0, Math.sin(d / 7.0));
					own = BASE + 10 + 38 * fall * wave * wave + 14 * fall;
				}
				default -> {
					double trench = Noise.step(0.82, 0.97, Noise.ridge(seed ^ 15, x, z, 80));
					own = BASE + 30 + 6 * Noise.at(seed ^ 16, x, z, 30) - 76 * trench;
				}
			}
			return (int) Math.round(Noise.mix(BASE, own, blend));
		}

		/** A tall thing: where it stands, how wide, how high, which kind and which way its eyes face. Null for none. */
		private double[] caster(int ix, int iz) {
			long key = ((long) ix << 32) ^ (iz & 0xffffffffL);
			double[] known = casters.get(key);
			if (known != null) {
				return known.length == 0 ? null : known;
			}
			double cx = (ix + 0.5) * GRID + (Noise.unit(Noise.hash(seed ^ 61, ix, iz)) - 0.5) * GRID * 0.7;
			double cz = (iz + 0.5) * GRID + (Noise.unit(Noise.hash(seed ^ 62, ix, iz)) - 0.5) * GRID * 0.7;
			int kind = kind(cx, cz);
			double presence = kind == 1 ? 0.95 : kind == 0 ? 0.55 : kind == 2 ? 0.45 : 0.4;
			double[] out = new double[0];
			if (Noise.unit(Noise.hash(seed ^ 63, ix, iz)) < presence && Math.hypot(cx, cz) > 40) {
				int shape = (int) (Noise.unit(Noise.hash(seed ^ 64, ix, iz)) * 4);
				double r = 1.6 + Noise.unit(Noise.hash(seed ^ 65, ix, iz)) * 2.2;
				double h = (kind == 1 ? 28 : 16) + Noise.unit(Noise.hash(seed ^ 66, ix, iz)) * (kind == 1 ? 30 : 28);
				out = new double[] {cx, cz, r, h, shape, Noise.unit(Noise.hash(seed ^ 67, ix, iz)) * Math.PI * 2};
			}
			if (casters.size() > 40000) {
				casters.clear();
			}
			casters.put(key, out);
			return out.length == 0 ? null : out;
		}

		/** Which way the shadows run for a flash: the unit step away from the point it went off. */
		double[] dir(long epoch) {
			double a = Noise.unit(Noise.hash(seed ^ 901, epoch, 7)) * Math.PI * 2;
			return new double[] {Math.cos(a), Math.sin(a)};
		}

		boolean shadow(int x, int z, long epoch) {
			double[] way = dir(epoch);
			return shadow(x, z, way[0], way[1]);
		}

		/** Whether a column is in the shadow of one of the tall things for a flash that throws it along (dx, dz). */
		boolean shadow(int x, int z, double dx, double dz) {
			int ix0 = Math.floorDiv(x, GRID), iz0 = Math.floorDiv(z, GRID);
			for (int ix = ix0 - 3; ix <= ix0 + 3; ix++) {
				for (int iz = iz0 - 3; iz <= iz0 + 3; iz++) {
					double[] o = caster(ix, iz);
					if (o == null) {
						continue;
					}
					double rx = x - o[0], rz = z - o[1];
					double r = o[2], len = o[3] * 1.25;
					if (rx * rx + rz * rz <= (r + 0.7) * (r + 0.7)) {
						return true;
					}
					double along = rx * dx + rz * dz, across = Math.abs(-rx * dz + rz * dx);
					if (along < 0 || along > len + 15) {
						continue;
					}
					switch ((int) o[4]) {
						case 0 -> {
							if (along <= len && across <= r * 1.5 * (1 - 0.3 * along / len) + 0.6) {
								return true;
							}
						}
						case 1 -> {
							double cap = r * 2.4, ex = (along - len) / (cap * 1.5), ey = across / cap;
							if ((along <= len && across <= Math.max(1.0, r * 0.5) * (1 - 0.5 * along / len) + 0.8) || ex * ex + ey * ey <= 1) {
								return true;
							}
						}
						case 2 -> {
							if (along <= len && across <= r * 1.5 * (1 - along / len) + 0.6) {
								return true;
							}
						}
						default -> {
							double crown = r * 2.6, ex = (along - len) / (crown * 1.4), ey = across / crown;
							if ((along <= len && across <= Math.max(1.0, r * 0.55) + 0.6) || ex * ex + ey * ey <= 1) {
								return true;
							}
						}
					}
				}
			}
			return false;
		}

		/** Up to two stretches of stone above the ground, low then high, for a spot this far from the middle of a tall thing. */
		private static int[] spans(int shape, double r, double h, double dist) {
			int[] out = {1, 0, 1, 0};
			switch (shape) {
				case 0 -> {
					if (dist <= r) {
						out[1] = (int) h;
					}
				}
				case 1 -> {
					if (dist <= Math.max(1.0, r * 0.5)) {
						out[1] = (int) h;
					}
					if (dist <= r * 2.4) {
						out[2] = (int) h - 2;
						out[3] = (int) h;
					}
				}
				case 2 -> {
					if (dist <= r) {
						out[1] = (int) (h * Math.min(1, (1 - dist / r) / 0.75));
					}
				}
				default -> {
					double crown = r * 2.6;
					if (dist <= Math.max(1.0, r * 0.55)) {
						out[1] = (int) (h * 0.7);
					}
					if (dist <= crown) {
						double dy = Math.sqrt(1 - (dist / crown) * (dist / crown)) * crown * 0.8;
						out[2] = (int) (h * 0.8 - dy);
						out[3] = (int) (h * 0.8 + dy);
					}
				}
			}
			return out;
		}

		@Override
		public int surface(int x, int z) {
			int top = ground(x, z), best = 0;
			int ix0 = Math.floorDiv(x, GRID), iz0 = Math.floorDiv(z, GRID);
			for (int ix = ix0 - 1; ix <= ix0 + 1; ix++) {
				for (int iz = iz0 - 1; iz <= iz0 + 1; iz++) {
					double[] o = caster(ix, iz);
					if (o == null) {
						continue;
					}
					double dist = Math.hypot(x - o[0], z - o[1]);
					if (dist > o[2] * 2.7) {
						continue;
					}
					int[] s = spans((int) o[4], o[2], o[3], dist);
					best = Math.max(best, Math.max(s[1], s[3]));
				}
			}
			return top + best;
		}

		@Override
		public int biome(int x, int z) {
			return kind(x, z);
		}

		@Override
		public void column(Column c) {
			int top = ground(c.x, c.z);
			c.set(c.minY, bed);
			c.fill(c.minY + 1, top - 3, bleach);
			for (int y = c.minY + 2; y < top - 3; y++) {
				if (Math.floorMod(y * 5 + c.x * 2 + c.z, 17) == 0) {
					c.set(y, halo);
				}
			}
			c.fill(top - 2, top - 1, glare);
			c.set(top, shadow(c.x, c.z, 0) ? umbra : glare);
			int ix0 = Math.floorDiv(c.x, GRID), iz0 = Math.floorDiv(c.z, GRID);
			for (int ix = ix0 - 1; ix <= ix0 + 1; ix++) {
				for (int iz = iz0 - 1; iz <= iz0 + 1; iz++) {
					double[] o = caster(ix, iz);
					if (o == null) {
						continue;
					}
					double dx = c.x - o[0], dz = c.z - o[1], dist = Math.hypot(dx, dz);
					if (dist > o[2] * 2.7) {
						continue;
					}
					int shape = (int) o[4];
					int[] s = spans(shape, o[2], o[3], dist);
					if (s[1] >= s[0]) {
						c.fill(top + s[0], top + s[1], bleach);
					}
					if (s[3] >= s[2]) {
						c.fill(top + s[2], top + s[3], bleach);
					}
					if (shape == 0 || shape == 2) {
						// Red eyes, a pair on the face the thing was given.
						int y = shape == 0 ? (int) o[3] - 8 : (int) (o[3] * 0.55);
						double rr = shape == 0 ? o[2] : o[2] * (1 - 0.75 * y / o[3]);
						double ang = Math.atan2(dz, dx);
						double near = Math.min(Math.abs(Math.atan2(Math.sin(ang - o[5] - 0.45), Math.cos(ang - o[5] - 0.45))),
							Math.abs(Math.atan2(Math.sin(ang - o[5] + 0.45), Math.cos(ang - o[5] + 0.45))));
						if (dist >= rr - 1.2 && dist <= rr + 0.2 && near < 0.16 && y >= 2) {
							c.set(top + y, eye);
						}
					}
				}
			}
		}

		@Override
		public void dress(Dresser d) {
			// Stones with a pair of red eyes on one face.
			d.scatter(1.1, -1, (x, y, z) -> {
				for (int dx = -1; dx <= 1; dx++) {
					for (int dy = 0; dy <= 2; dy++) {
						for (int dz = -1; dz <= 1; dz++) {
							d.set(x + dx, y + dy, z + dz, bleach);
						}
					}
				}
				int face = d.range(0, 3);
				int ex = face == 0 ? 1 : face == 1 ? -1 : 0, ez = face == 2 ? 1 : face == 3 ? -1 : 0;
				d.set(x + ex + (ez != 0 ? -1 : 0), y + 1, z + ez + (ex != 0 ? -1 : 0), eye);
				d.set(x + ex + (ez != 0 ? 1 : 0), y + 1, z + ez + (ex != 0 ? 1 : 0), eye);
			});
			// Flats: rings of lens flare lying on the white.
			d.scatter(0.6, 0, (x, y, z) -> {
				d.disc(x, y - 1, z, d.range(4.0, 7.0), false, disc);
				d.disc(x, y - 1, z, d.range(1.5, 2.5), false, glare);
			});
			// Rings: bleached arches across the ridges.
			d.scatter(0.25, 2, (x, y, z) -> d.arch(x, y - 1, z, d.range(0.0, Math.PI), d.range(16.0, 28.0), d.range(8.0, 16.0), 1.6, bleach));
			// Pits: spikes of white standing in the trenches.
			d.scatter(0.6, 3, (x, y, z) -> d.spike(x, y, z, d.range(1.5, 3.0), d.range(8, 18), d.range(-0.3, 0.3), d.range(-0.3, 0.3), bleach));
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("flashbulb_glare", "Flash Glare", 0.4, 0, "White enough to hurt. It comes away under your boots like new snow and it is not cold.");
		kit.block("flashbulb_umbra", "Umbra", 1.6, 0, "The dark where something stood in the way. It is solid. Nobody has said why.");
		kit.block("flashbulb_bleach", "Bleached Rock", 1.1, 0, "Whatever colour it was has been washed out. It keeps the shape of the rock.");
		kit.block("flashbulb_halo", "Halo Stone", 0.9, 5, "The glow that goes round anything bright. It stays when the light has gone.");
		kit.ore("flashbulb_popglass", "Popglass", 0, -20, 150, 0, Items.AMETHYST_SHARD, "Glass that went off once. The crack in it is the shape of the bang.");
		kit.ore("flashbulb_shadowslate", "Shadowslate", 1, -40, 130, 0, Items.COAL, "Slate cut from the dark under things. It weighs nothing until it is dropped.");
		kit.ore("flashbulb_glaresilver", "Glaresilver", 2, -64, 60, 4, Items.IRON_INGOT, "Silver that was in the way of the flash. It has not stopped shining.");
		kit.ore("flashbulb_redeye_garnet", "Redeye Garnet", 3, -64, 10, 3, Items.REDSTONE, "Every red eye in the place, once. It looks at you from the inside of the rock.");
		kit.part("flashbulb_red_lens", "Red Lens", Items.ENDER_EYE, "The one red eye, taken out. It still looks at the same point.");

		kit.armour(SET, "Shade", new String[] {"Lens Mask", "Cut-Out Plate", "Flat Greaves", "Drop Shadows"}, 0x15151C, 1.0,
				"A flat cut out of shadow with a red lens for each eye. From the side there is nothing there.", CRIT_CHANCE, 25, SPEED, 10)
			.two("Underexposed. +60 Defense and +30 Speed.", DEFENSE, 60, SPEED, 30)
			.four("Flat: the white does not give way under you and the flash does not dazzle you. While you stand on a shadow you have 120 more Defense.", STRENGTH, 40)
			.always(player -> {
				if (Acts.every(player, "flashbulb_flat", 1) && shaded(player)) {
					act.buff(player, "flashbulb_flat", 1.5, DEFENSE, 120);
				}
			})
			.on(1, Kit.onHurt("Red Eye", 10, "With the whole set worn, a hit after ten quiet seconds fires both lenses. Everything within six blocks is blinded for three seconds and slowed.", (player, attacker) -> {
				if (Gear.setForm(player, SET) <= 0) {
					return;
				}
				Vec3 at = player.position();
				Gear.nearby(player.level(), at, 6, Gear.enemies(player)).forEach(each -> {
					Acts.effect(each, MobEffects.BLINDNESS, 3, 0);
					Acts.effect(each, MobEffects.SLOWNESS, 3, 2);
				});
				Sfx.burst(player.level(), at.add(0, 1.6, 0), ParticleTypes.END_ROD, 40, 0.6);
				Acts.sound(player, "block.beacon.deactivate", 1.4, 1.8);
			})).winged().make();

		kit.gear("flashbulb_silhouette", "Silhouette", ItemKind.SWORD, true, "A blade with no thickness. Held side-on it is not there.",
			List.of(Kit.click("Cast Shadow", 70, 9, "Throws your shadow forward fourteen blocks. Everything it crosses is cut for 235 and blinded for two seconds. You have 80 more Defense for four seconds.", player -> {
				List<LivingEntity> hit = act.lance(player, SHADE, 14, 2, 235);
				hit.forEach(each -> Acts.effect(each, MobEffects.BLINDNESS, 2, 0));
				act.buff(player, "flashbulb_silhouette", 4, DEFENSE, 80);
				Acts.sound(player, "entity.firework_rocket.launch", 1.2, 0.7);
			})), DAMAGE, 205, STRENGTH, 85, CRIT_DAMAGE, 50, SPEED, 10);
		kit.gear("flashbulb_red_eye_pen", "Red Eye Pen", ItemKind.DAGGER, false, "It does not cut. It is a small bright light held very close.",
			List.of(Kit.onHit("Red Eye", 0, "A hit on something standing on white ground cuts for 150 more and blinds it for two seconds.", (player, target) -> {
				if (onWhite(target)) {
					act.strike(player, target, 150);
					Acts.effect(target, MobEffects.BLINDNESS, 2, 0);
					Sfx.burst(player.level(), target.position().add(0, 1.4, 0), ParticleTypes.END_ROD, 8, 0.2);
				}
			})), DAMAGE, 148, STRENGTH, 65, CRIT_CHANCE, 25, CRIT_DAMAGE, 55, SPEED, 14);
		kit.gear("flashbulb_tripod", "Tripod Leg", ItemKind.SPEAR, false, "One leg of three. It will stand up by itself if you let it.",
			List.of(Kit.click("Long Exposure", 60, 14, "Opens the shutter on the spot you look at for three seconds. Everything within four blocks is held slow. When it closes they are cut for 340 and blinded.", player -> {
				Vec3 at = Acts.aim(player, 16);
				Acts.patch(player, at, WHITE, 4, 60, each -> Acts.effect(each, MobEffects.SLOWNESS, 1, 3));
				Tasks.later(60, () -> act.blast(player, at, WHITE, 4, 2, 340, hit -> hit.forEach(each -> Acts.effect(each, MobEffects.BLINDNESS, 1.5, 0))));
				Acts.sound(player, "block.beacon.power_select", 1.2, 0.6);
			})), DAMAGE, 176, STRENGTH, 85, SPEED, 8);
		kit.gear("flashbulb_dark_slide", "Dark Slide", ItemKind.AXE, false, "The cover that goes over the plate. It was the heaviest thing in the bag.",
			List.of(Kit.click("Slide In", 55, 8, "Leaps eight blocks forward. On landing everything within three and a half blocks is cut for 260 and thrown up.", player -> {
				Acts.leap(player, 1.6, 0.35);
				Tasks.later(12, () -> act.blast(player, player.position(), 0x303040, 3.5, 4, 260, hit -> hit.forEach(each -> {
					if (!Gear.resistsControl(each)) {
						each.setDeltaMovement(0, 0.6, 0);
						each.needsSync = true;
					}
				})));
				Acts.sound(player, "item.axe.strip", 1.2, 0.6);
			})), DAMAGE, 214, STRENGTH, 95, DEFENSE, 15);
		kit.gear("flashbulb_flash_gun", "Flash Gun", ItemKind.STAFF, false, "A bright dish on a handle. It was meant to be held a long way from the camera and the person.",
			List.of(Kit.click("Pop", 50, 6, "A burst at the spot you look at, six blocks across. It cuts for 190 and blinds for three seconds.", player -> {
				Vec3 at = Acts.aim(player, 18);
				act.blast(player, at, WHITE, 6, 6, 190, hit -> hit.forEach(each -> Acts.effect(each, MobEffects.BLINDNESS, 3, 0)));
				Sfx.burst(player.level(), at.add(0, 1, 0), ParticleTypes.END_ROD, 50, 0.8);
				Acts.sound(player, "entity.firework_rocket.blast", 1.2, 1.2);
			})), DAMAGE, 82, INTELLIGENCE, 226);

		kit.tool(ItemKind.PICKAXE, "flashbulb_gaffer_pick", "Gaffer's Pick", "Hung on a rig for forty years and it never once held a light.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "flashbulb_grip_axe", "Grip Axe", "For the stands, the flats and anybody who calls it a prop.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "flashbulb_reflector_spade", "Reflector Spade", "A big round dish with a handle. It throws what it picks up.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "flashbulb_boom_hook", "Boom Hook", "Reaches over the top of the shot without getting into it.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "flashbulb_cable_rod", "Cable Rod", "Two hundred feet of cable and nothing at the end of it.", null, INTELLIGENCE, 20);

		kit.charm("flashbulb_neutral_filter", "Neutral Filter", Items.SPYGLASS, "Cuts everything by the same amount. It is the fairest thing in the bag.",
			"While you stand on a shadow you mend 1.5% of your health every four seconds.", player -> {
				if (shaded(player) && Acts.every(player, "flashbulb_neutral_filter", 4)) {
					Acts.heal(player, 0.015);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("flashbulb_self_timer", "Self Timer", Items.CLOCK, "Ten seconds to get into the picture. It has been running for some time.",
			"While you sneak you have 60 more Crit Chance and 30 more Speed.", player -> {
				if (player.isShiftKeyDown()) {
					act.buff(player, "flashbulb_self_timer", 1, CRIT_CHANCE, 60, SPEED, 30);
				}
			}, HEALTH, 35, STRENGTH, 15);
		kit.food("flashbulb_pop_rocks", "Pop Rocks", Items.BREAD, "They go off in your mouth. A sign says it is meant to.", "Eat",
			"Heals 20% of your health and gives 40 more Strength for 30 seconds.", 25, player -> {
				Acts.heal(player, 0.2);
				act.buff(player, "flashbulb_pop_rocks", 30, STRENGTH, 40);
			}, "minecraft:bread", 1, "minecraft:sugar", 1);
		kit.food("flashbulb_dark_broth", "Dark Broth", Items.HONEY_BOTTLE, "Thick, black and warm. It was ladled out of a shadow and nobody asked which.", "Drink",
			"Heals 40% of your health and gives 50 more Defense for 20 seconds.", 40, player -> {
				Acts.heal(player, 0.4);
				act.buff(player, "flashbulb_dark_broth", 20, DEFENSE, 50);
			}, "minecraft:glass_bottle", 1, "minecraft:ink_sac", 1);
		kit.odd("flashbulb_grey_card", "Grey Card", Items.PAPER, "A card that is eighteen percent grey. It is the only honest thing in the camera bag.",
			Kit.click("Meter", 50, 30, "Holds a shade over you for ten seconds, seven blocks across. Enemies in it are slowed and cut for 40 twice a second. You have 120 more Defense while it holds.", player -> {
				Vec3 at = player.position();
				act.buff(player, "flashbulb_grey_card", 10, DEFENSE, 120);
				Acts.patch(player, at, SHADE, 7, 200, each -> {
					act.strike(player, each, 40);
					Acts.effect(each, MobEffects.SLOWNESS, 2, 1);
				});
				Sfx.circle(player.level(), at.add(0, 0.3, 0), 7, ParticleTypes.ASH, 40);
				Acts.sound(player, "block.beacon.deactivate", 1.2, 0.7);
			}));

		creatures(kit);
		site("flashbulb_survey", "The Survey Line", 4, "flashbulb_cutout", "flashbulb_cutout", "flashbulb_popper");
		site("flashbulb_shadow_row", "The Shadow Row", 3, "flashbulb_popper", "flashbulb_popper", "flashbulb_cutout");
		site("flashbulb_spent_heap", "The Spent Heap", 3, "flashbulb_cutout", "flashbulb_popper", "flashbulb_cutout");
		site("flashbulb_birdie", "The Birdie", 3, "flashbulb_popper", "flashbulb_cutout", "flashbulb_popper");
		kit.loot("flashbulb_survey", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("flashbulb_pop_rocks", 1, 3, 0.6), Loot.rare("flashbulb_neutral_filter", 0.02));
		kit.loot("flashbulb_shadow_row", Loot.drop("minecraft:coal", 3, 9, 0.7), Loot.drop("flashbulb_dark_broth", 1, 2, 0.5), Loot.rare("flashbulb_self_timer", 0.02));
		kit.loot("flashbulb_spent_heap", Loot.drop("minecraft:glass_bottle", 2, 6, 0.7), Loot.drop("flashbulb_pop_rocks", 1, 3, 0.6), Loot.rare("flashbulb_grey_card", 0.02));
		kit.loot("flashbulb_birdie", Loot.drop("minecraft:feather", 4, 12, 0.7), Loot.drop("flashbulb_pop_rocks", 1, 3, 0.6), Loot.rare("flashbulb_self_timer", 0.02));
		kit.loot("flashbulb_red_eye_floor", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("flashbulb_dark_broth", 2, 4, 0.8));
		kit.loot("flashbulb_the_flash", Loot.drop("flashbulb_grey_card", 1, 1, 1.0), Loot.drop("flashbulb_pop_rocks", 2, 4, 0.8));
		kit.loot("flashbulb_posed_hole", Loot.drop("minecraft:paper", 3, 8, 0.7));
		kit.loot("flashbulb_post", Loot.drop("flashbulb_pop_rocks", 2, 4, 0.8), Loot.drop("flashbulb_dark_broth", 1, 3, 0.7));
	}

	private void creatures(Kit kit) {
		cutout = kit.creature(MobType.define("flashbulb_cutout", EntityTypes.ZOMBIE).name("Cutout").hp(24).speed(0.9).every(10, mob -> {
			// Quick on a shadow and wading on the white. It knows which it is standing on.
			if (shaded(mob)) {
				Acts.effect(mob, MobEffects.SPEED, 1, 1);
			} else if (onWhite(mob)) {
				Acts.effect(mob, MobEffects.SLOWNESS, 1, 1);
			}
		}), Look.suit("flashbulb_cutout").withHead());
		popper = kit.creature(MobType.define("flashbulb_popper", EntityTypes.SKELETON).name("Popper").hp(20).speed(0.8).every(80, mob -> {
			// It marks a spot at your feet. Step off it before it goes.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 324) {
				Vec3 at = player.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 2.2, 24, WHITE).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 2.2) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.05).knockback(0));
						Acts.effect(player, MobEffects.BLINDNESS, 3, 0);
					}
				});
				Acts.sound(mob, "block.beacon.power_select", 1.2, 1.6);
			}
		}), Look.suit("flashbulb_popper").withHead());
		MobType photographer = kit.creature(MobType.define("flashbulb_photographer", EntityTypes.VINDICATOR).name("Photographer").hp(46).speed(1.0).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:iron_sword").every(70, mob -> {
				// Say cheese. Everyone near it is hit unless they are standing on a shadow.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 144) {
					Vec3 at = mob.position();
					Telegraph.circle((ServerLevel) mob.level(), at, 6, 30, RED).onFire(() -> {
						for (ServerPlayer each : ((ServerLevel) mob.level()).players()) {
							if (each.isAlive() && each.position().distanceTo(at) <= 6 && !shaded(each)) {
								Damage.deal(each, mob, Hit.mob(Vitals.maxHp(each) * 0.09).knockback(0));
								Acts.effect(each, MobEffects.BLINDNESS, 2, 0);
							}
						}
					});
					Acts.sound(mob, "block.beacon.activate", 1.4, 1.8);
				}
			}), Look.suit("flashbulb_photographer").withHead());
		local(cutout, 6);
		local(popper, 4);
		hunter(photographer);
		body = kit.creature(CopyBoss.body("flashbulb_red_eye", "Red Eye", EntityTypes.ZOMBIE, 2.8), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new RedEye(this, level, centre, participants);
	}

	/**
	 * Red Eye: every red eye in the copy gathered into one, hanging where the flash comes from. It raises shades and fires the flash
	 * so that only whoever is behind one is spared, opens wide and punishes whoever looks, marks spots and lines in red and turns the
	 * rings of the floor over from white to black and back so that nothing under the fight stays put.
	 */
	private static final class RedEye extends CopyBoss {
		private final Vec3 middle;
		private final List<BlockPos> risen = new ArrayList<>();
		/** Whether the floor is the other way round from how the fight found it. */
		private boolean turned;

		RedEye(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("flashbulb_neutral_filter", 0.06), rare("flashbulb_self_timer", 0.06));
			middle = centre;
			basicAttack(pct(9), 1.7);
			move(flash("Flash"), 2.2, 14);
			move(gaze(), 1.6, 12);
			move(circles("Red Spots", RED, 3.0, 13, null, target -> {
				List<Vec3> spots = round(target.position(), 4, 4.5, boss().getRandom().nextDouble() * 6);
				spots.add(target.position());
				return spots;
			}), 1.4, 9);
			move(lanes("Red Line", RED, 2.0, 15, target -> {
				Vec3 way = com.civilcraft.slayer.Kit.flat(target.position().subtract(boss().position()));
				return List.of(boss().position(), boss().position().add(way.scale(30)));
			}), 1.4, 8);
			move(turnOver(), 1.8, 16);
			move(flash("Second Exposure").fromPhase(2), 1.6, 22);
			phase(0.6, () -> {
				say("&7Something small in the white has noticed the light and gone red.");
				call(popper, 2, 9);
			});
			phase(0.3, () -> {
				say("&7A flat shape stands up out of a shadow. It is facing you.");
				call(cutout, 2, 9);
			});
		}

		private void drop() {
			for (BlockPos each : risen) {
				if (level().getBlockState(each).getBlock() == Blk.of("black_concrete").getBlock()) {
					level().setBlock(each, Blk.of("air"), Block.UPDATE_CLIENTS);
				}
			}
			risen.clear();
		}

		/** Four black posts stand up round the floor. Only the dark behind a post is safe from what comes next. */
		private Move flash(String name) {
			return Move.of(name, (fight, target, windup) -> {
				Vec3 at = boss().position();
				drop();
				List<Vec3> posts = round(at, 4, 11, boss().getRandom().nextDouble() * 6);
				BlockState dark = Blk.of("black_concrete");
				for (Vec3 post : posts) {
					BlockPos base = BlockPos.containing(post.x, at.y, post.z);
					for (int dx = 0; dx < 2; dx++) {
						for (int dz = 0; dz < 2; dz++) {
							for (int dy = 0; dy < 5; dy++) {
								BlockPos pos = base.offset(dx, dy, dz);
								if (level().getBlockState(pos).isAir()) {
									level().setBlock(pos, dark, Block.UPDATE_CLIENTS);
									risen.add(pos);
								}
							}
						}
					}
					Vec3 way = com.civilcraft.slayer.Kit.flat(post.subtract(at));
					Telegraph.line(level(), post.add(way.scale(1.5)), post.add(way.scale(16)), 4.4, windup, SHADE);
				}
				Acts.sound(boss(), "block.beacon.power_select", 3, 0.5);
				Tasks.later(windup / 2, () -> Acts.sound(boss(), "block.beacon.power_select", 3, 1.1));
				Telegraph mark = Telegraph.ring(level(), at, 27, 28, windup, WHITE);
				fight.mark(mark, () -> {
					Sfx.burst(level(), at.add(0, 3, 0), ParticleTypes.END_ROD, 120, 1.6);
					Acts.sound(boss(), "entity.firework_rocket.blast", 3, 0.6);
					for (ServerPlayer player : present()) {
						if (!covered(player.position(), posts, at)) {
							Damage.deal(player, boss(), Hit.mob(pct(26)).knockback(0));
							Acts.effect(player, MobEffects.BLINDNESS, 2, 0);
						}
					}
					Tasks.later(60, this::drop);
				});
			});
		}

		/** Whether somebody is in the dark behind one of the posts, looking from the boss. */
		private boolean covered(Vec3 spot, List<Vec3> posts, Vec3 from) {
			for (Vec3 post : posts) {
				Vec3 way = com.civilcraft.slayer.Kit.flat(post.subtract(from));
				Vec3 rel = spot.subtract(post).multiply(1, 0, 1);
				double along = rel.dot(way), across = Math.abs(rel.x * way.z - rel.z * way.x);
				if (along >= 0.5 && along <= 17 && across <= 2.6) {
					return true;
				}
			}
			return false;
		}

		/** The eye opens wide. Whoever is still looking at it when it does is hit. */
		private Move gaze() {
			return Move.of("Look Away", (fight, target, windup) -> {
				Vec3 at = boss().position();
				Acts.sound(boss(), "block.bell.resonate", 3, 0.5);
				Telegraph mark = Telegraph.circle(level(), at, 7, windup, RED);
				fight.mark(mark, () -> {
					Vec3 eyeAt = at.add(0, 3.6, 0);
					for (ServerPlayer player : present()) {
						Vec3 to = eyeAt.subtract(player.getEyePosition()).normalize();
						if (player.getLookAngle().dot(to) > 0.5) {
							Damage.deal(player, boss(), Hit.mob(pct(24)).knockback(0));
							Acts.effect(player, MobEffects.BLINDNESS, 2.5, 0);
						}
					}
					Sfx.burst(level(), eyeAt, ParticleTypes.END_ROD, 40, 0.8);
				});
			});
		}

		/** The rings of the floor that are black turn white and the white ones turn black. Whoever is on a ring that turns white is caught. */
		private Move turnOver() {
			return Move.of("Turn Over", (fight, target, windup) -> {
				Block black = Blk.of("black_concrete").getBlock();
				int floorY = BlockPos.containing(middle).below().getY();
				List<double[]> rings = new ArrayList<>();
				for (int ring = 0; ring < 6; ring++) {
					BlockPos sample = BlockPos.containing(middle.x + ring * 4 + 2, floorY, middle.z);
					if (level().getBlockState(sample).getBlock() == black) {
						rings.add(new double[] {ring * 4, ring * 4 + 4});
						Telegraph.ring(level(), middle, Math.max(0.5, ring * 4), ring * 4 + 4, windup, WHITE);
					}
				}
				Acts.sound(boss(), "block.beacon.power_select", 3, 0.8);
				Telegraph mark = Telegraph.circle(level(), middle, 1, windup, WHITE);
				fight.mark(mark, () -> {
					for (ServerPlayer player : present()) {
						double d = Math.hypot(player.getX() - middle.x, player.getZ() - middle.z);
						for (double[] ring : rings) {
							if (d >= ring[0] && d < ring[1]) {
								Damage.deal(player, boss(), Hit.mob(pct(16)).knockback(0));
								Acts.effect(player, MobEffects.SLOWNESS, 3, 2);
							}
						}
					}
					turn();
					Acts.sound(boss(), "block.glass.break", 3, 0.6);
				});
			});
		}

		private void turn() {
			BlockState white = Blk.of("cc:flashbulb_bleach"), black = Blk.of("black_concrete");
			BlockPos under = BlockPos.containing(middle).below();
			for (int dx = -24; dx <= 24; dx++) {
				for (int dz = -24; dz <= 24; dz++) {
					if (dx * dx + dz * dz > 576) {
						continue;
					}
					BlockPos pos = under.offset(dx, 0, dz);
					Block now = level().getBlockState(pos).getBlock();
					if (now == white.getBlock()) {
						level().setBlock(pos, black, Block.UPDATE_CLIENTS);
					} else if (now == black.getBlock()) {
						level().setBlock(pos, white, Block.UPDATE_CLIENTS);
					}
				}
			}
			turned = !turned;
		}

		@Override
		protected void dress() {
			hideBody(boss());
			onCleanup(this::drop);
			onCleanup(() -> {
				if (turned) {
					turn();
				}
			});
			BlockState red = Blk.of("red_concrete"), lamp = Blk.of("sea_lantern"), dark = Blk.of("black_concrete"), white = Blk.of("white_concrete"),
				glass = Blk.of("white_stained_glass");
			Body eye = Body.on(boss())
				.block(red, 0, 3.6, 0, 4.2f, 4.2f, 4.2f)
				.block(lamp, 0, 3.6, 0, 5.4f, 0.8f, 5.4f).block(lamp, 0, 3.6, 0, 0.8f, 5.4f, 5.4f).block(lamp, 0, 3.6, 0, 5.4f, 5.4f, 0.8f)
				.block(dark, 2.3, 3.6, 0, 1.6f, 1.6f, 1.6f).block(dark, -2.3, 3.6, 0, 1.6f, 1.6f, 1.6f)
				.block(dark, 0, 3.6, 2.3, 1.6f, 1.6f, 1.6f).block(dark, 0, 3.6, -2.3, 1.6f, 1.6f, 1.6f)
				.block(dark, 0, 5.9, 0, 1.6f, 1.6f, 1.6f).block(dark, 0, 1.3, 0, 1.6f, 1.6f, 1.6f)
				.block(white, 2.6, 3.6, 0, 0.5f, 0.5f, 0.5f).block(white, -2.6, 3.6, 0, 0.5f, 0.5f, 0.5f)
				.block(white, 0, 3.6, 2.6, 0.5f, 0.5f, 0.5f).block(white, 0, 3.6, -2.6, 0.5f, 0.5f, 0.5f)
				.block(glass, 5.2, 3.6, 0, 3.6f, 0.4f, 0.4f).block(glass, -5.2, 3.6, 0, 3.6f, 0.4f, 0.4f)
				.block(glass, 0, 3.6, 5.2, 0.4f, 0.4f, 3.6f).block(glass, 0, 3.6, -5.2, 0.4f, 0.4f, 3.6f)
				.block(glass, 0, 7.4, 0, 0.4f, 3.0f, 0.4f).block(glass, 0, -0.4, 0, 0.4f, 1.8f, 0.4f);
			eye.start();
			onCleanup(eye::stop);
		}
	}
}
