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
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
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
 * Copy A8, Outlook Fine. Made from a forecast that said fine. The sun stays overhead and the sky is too blue. Promenade sands with
 * deckchairs and windbreaks, chalk downs that stand up into cliffs and arches with kites on poles, shallows with sandbars and piers
 * and sea stacks, and heights terraced in rings like the lines on a pressure chart. The one thing it does is read the outlook: every
 * so often it names a bright spell somewhere near and a spell is worth walking to.
 */
public final class OutlookFine extends Copy {
	private static final String[] PARTS = {"promenade_sands", "chalk_downs", "bright_shallows", "isobar_heights"};
	private static final int SUN = 0xFFD84A;
	private static final int BLUE = 0x4FA6F0;
	private static final int CREAM = 0xFFF1C8;
	private static final Map<UUID, Day> DAYS = new HashMap<>();
	private static final Map<UUID, Long> SAT = new HashMap<>();
	private static MobType deckchair;
	private static MobType kite;
	private static MobType body;
	private Acts acts;

	public OutlookFine() {
		super(Letter.A, 8, "Outlook Fine", 0x56B8F8);
	}

	@Override
	public String subject() {
		return "one forecast, issued 06:00, contractor not named";
	}

	@Override
	public String subjectPlace() {
		return "outlook_forecast_kiosk";
	}

	@Override
	public String thinPointPlace() {
		return "outlook_empty_station";
	}

	@Override
	public String postPlace() {
		return "outlook_post";
	}

	/** What one person has been told by the forecast. Everything here is theirs alone. */
	private static final class Day {
		long nextBulletin;
		long nextVan;
		long nextDrop;
		Vec3 spot;
		long until;
		int stay;
		double lastX;
		double lastZ;
		int still;

		Day(long now, int spread) {
			nextBulletin = now + 200;
			nextVan = now + 6000 + spread;
			nextDrop = now + 9000 + spread;
		}
	}

	private static String compass(double dx, double dz) {
		String[] names = {"east", "south-east", "south", "south-west", "west", "north-west", "north", "north-east"};
		return names[Math.floorMod((int) Math.round(Math.atan2(dz, dx) / (Math.PI / 4)), 8)];
	}

	@Override
	public String arrival() {
		return "Outlook: fine. Light winds. The sun is directly overhead and a van is playing somewhere.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:bright_sand", "cc:fair_chalk", "cc:contour_stone");
	}

	@Override
	public String bossPlace() {
		return "outlook_map_room";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Shore(seed);
	}

	/**
	 * Once a second for each person here. The forecast names a bright spell somewhere near and keeps it for ninety seconds. Stand in
	 * it for three and you are mended. Three small things happen here that nobody has an answer for: a van plays a tune from nowhere,
	 * one drop of rain lands on you and the forecast says fine, and if you stand still in the open for long enough somebody remarks
	 * on the weather.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		long now = level.getGameTime();
		Day day = DAYS.computeIfAbsent(player.getUUID(), id -> new Day(now, level.getRandom().nextInt(6000)));
		if (day.spot == null && now >= day.nextBulletin) {
			double a = level.getRandom().nextDouble() * Math.PI * 2, dist = 28 + level.getRandom().nextDouble() * 24;
			int sx = (int) Math.round(player.getX() + Math.cos(a) * dist), sz = (int) Math.round(player.getZ() + Math.sin(a) * dist);
			int sy = Math.max(new Shore(level.getSeed()).surface(sx, sz), Shore.SEA) + 1;
			day.spot = new Vec3(sx + 0.5, sy, sz + 0.5);
			day.until = now + 1800;
			day.stay = 0;
			Txt.send(player, "&bOutlook: fine. &7A bright spell " + (int) dist + " blocks to the " + compass(Math.cos(a), Math.sin(a)) + ".");
			Acts.sound(player, "block.amethyst_block.chime", 1, 1.4);
		}
		if (day.spot != null) {
			if (now > day.until) {
				day.spot = null;
				day.nextBulletin = now + 1200 + level.getRandom().nextInt(1200);
				Txt.send(player, "&7Outlook: fine. The bright spell has moved on.");
			} else {
				Sfx.circle(level, day.spot.add(0, 0.3, 0), 2.6, ParticleTypes.END_ROD, 24);
				Sfx.burst(level, day.spot.add(0, 4, 0), ParticleTypes.GLOW, 6, 0.3);
				boolean inside = Math.hypot(player.getX() - day.spot.x, player.getZ() - day.spot.z) < 3 && Math.abs(player.getY() - day.spot.y) < 6;
				day.stay = inside ? day.stay + 1 : 0;
				if (day.stay >= 3 && acts != null) {
					Acts.heal(player, 0.5);
					acts.buff(player, "fine_day", 90, DEFENSE, 60, SPEED, 20);
					Acts.sound(player, "entity.player.levelup", 1, 1.3);
					Sfx.burst(level, player.getEyePosition(), ParticleTypes.END_ROD, 24, 0.3);
					Txt.send(player, "&eFine. It said fine.");
					day.spot = null;
					day.nextBulletin = now + 2400;
				}
			}
		}
		if (now >= day.nextVan) {
			day.nextVan = now + 12000 + level.getRandom().nextInt(6000);
			double b = level.getRandom().nextDouble() * Math.PI * 2;
			Vec3 from = player.position().add(Math.cos(b) * 36, 6, Math.sin(b) * 36);
			double[] tune = {1.0, 1.26, 1.5, 1.26, 1.0, 0.75};
			for (int i = 0; i < tune.length; i++) {
				double pitch = tune[i];
				Tasks.later(i * 7, () -> Acts.sound(level, from, "block.note_block.chime", 1.2, pitch));
			}
		}
		if (now >= day.nextDrop && level.canSeeSky(player.blockPosition())) {
			day.nextDrop = now + 16000 + level.getRandom().nextInt(8000);
			Sfx.burst(level, player.getEyePosition().add(0, 1.4, 0), ParticleTypes.FALLING_WATER, 1, 0.0);
			Acts.sound(player, "block.pointed_dripstone.drip_water", 1, 1.0);
			Tasks.later(30, () -> Txt.actionBar(player, "&bOutlook: fine."));
		}
		double moved = Math.hypot(player.getX() - day.lastX, player.getZ() - day.lastZ);
		day.lastX = player.getX();
		day.lastZ = player.getZ();
		if (moved < 0.4 && level.canSeeSky(player.blockPosition())) {
			day.still++;
			if (day.still >= 30) {
				day.still = -300;
				Txt.send(player, "&7&oNice day for it.");
			}
		} else if (day.still > 0) {
			day.still = 0;
		}
	}

	/**
	 * Four kinds of ground in cells about 240 blocks across. Sands are dune and ripple with rock pools held in rings of stone. Downs
	 * climb onto plateaus whose edges are chalk cliffs, with dry valleys cut into the tops. Shallows are warm and bright with sandbars
	 * coming up through them and chalk stacks standing in the water, and piers run out over them. Heights rise in terraces seven
	 * blocks across with a blue line along each edge, the way a pressure chart is drawn.
	 */
	private static final class Shore extends Land {
		static final int SEA = 72;
		private final BlockState bedrock = b("bedrock"), sand = b("cc:bright_sand"), chalk = b("cc:fair_chalk"), contour = b("cc:contour_stone"), plank = b("cc:deck_plank"),
			grass = b("grass_block"), dirt = b("dirt"), water = b("water"), line = b("light_blue_concrete"), air = b("air"), fence = b("spruce_fence"), lantern = b("lantern"),
			pile = b("stripped_oak_log[axis=y]"), slab = b("oak_slab[type=bottom]"), stairN = b("oak_stairs[facing=north]"), stairS = b("oak_stairs[facing=south]"),
			stairE = b("oak_stairs[facing=east]"), stairW = b("oak_stairs[facing=west]"), blueW = b("blue_wool"), whiteW = b("white_wool"), redW = b("red_wool"),
			yellowW = b("yellow_wool"), carpetB = b("blue_carpet"), carpetW = b("white_carpet"), leaves = b("oak_leaves[persistent=true]"), bloom = b("flowering_azalea_leaves[persistent=true]"),
			wall = b("stone_brick_wall"), blueC = b("blue_concrete"), redC = b("red_concrete"), poppy = b("poppy"), dandelion = b("dandelion"), cornflower = b("cornflower"),
			daisy = b("oxeye_daisy");
		private final int[][] backs = {{0, 1}, {0, -1}, {1, 0}, {-1, 0}};

		Shore(long seed) {
			super(seed);
		}

		@Override
		public int seaLevel() {
			return SEA + 1;
		}

		/** Everything one column needs to know about the ground there. */
		private final class Here {
			int kind;
			double blend;
			double h;
			int poolTo = Integer.MIN_VALUE;
			boolean rocks;
			boolean cliff;
			boolean stack;
			boolean line;

			Here(int x, int z) {
				Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 240);
				kind = (int) (cell.roll(1) * 4);
				blend = Noise.step(2, 46, cell.edge());
				double base = SEA + 5 + 4 * Noise.layers(seed ^ 2, x, z, 300, 3);
				double own;
				switch (kind) {
					case 0 -> {
						double dune = 0.5 + 0.5 * Noise.layers(seed ^ 3, x, z, 55, 3);
						own = SEA + 2 + 11 * Math.pow(dune, 1.5) + 1.2 * Math.sin((x * 0.6 + z * 0.8) / 6.0 + 3 * Noise.at(seed ^ 4, x, z, 50));
						Noise.Cell hole = Noise.cell(seed ^ 5, x, z, 52);
						if (hole.roll(1) < 0.4 && blend > 0.6) {
							double r = 4 + hole.roll(2) * 4, t = hole.distance() / r, level = SEA + 3 + hole.roll(3) * 4;
							own = Noise.mix(own, level + 1, 1 - Noise.step(1.0, 1.5, t));
							if (t < 1.0) {
								own = level + 1 - 6 * (1 - t * t);
								poolTo = (int) Math.round(level);
							} else if (t < 1.35) {
								rocks = true;
							}
						}
					}
					case 1 -> {
						double hill = 0.5 + 0.5 * Noise.layers(seed ^ 11, x, z, 120, 3);
						double mesa = Noise.step(0.06, 0.16, Noise.at(seed ^ 12, x, z, 250));
						cliff = mesa > 0.04 && mesa < 0.96;
						own = SEA + 8 + 20 * hill + 52 * mesa + 4 * Noise.layers(seed ^ 13, x, z, 24, 2) * mesa;
						own -= 12 * Math.pow(Noise.ridge(seed ^ 14, x, z, 80), 2) * mesa;
					}
					case 2 -> {
						own = SEA - 4 + 2 * Noise.layers(seed ^ 21, x, z, 60, 2) + 7 * Math.pow(Noise.ridge(seed ^ 22, x, z, 70), 2.2);
						Noise.Cell rock = Noise.cell(seed ^ 23, x, z, 90);
						if (rock.roll(1) < 0.3 && blend > 0.7) {
							double r = 3 + rock.roll(2) * 4, t = rock.distance() / r;
							if (t < 1) {
								own = Math.max(own, SEA + 6 + rock.roll(3) * 26 * Math.sqrt(1 - t * t * t));
								stack = true;
							}
						}
					}
					default -> {
						double v = 0.5 + 0.5 * Noise.layers(seed ^ 31, x, z, 170, 3);
						double raw = SEA + 8 + 72 * Math.pow(v, 1.25), q = raw / 7.0, f = q - Math.floor(q);
						own = Math.floor(q) * 7 + 7 * Noise.step(0.35, 1.0, f);
						line = f > 0.94 || f < 0.04;
					}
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
			return (int) (Noise.cell(seed ^ 1, x, z, 240).roll(1) * 4);
		}

		@Override
		public void column(Column c) {
			Here h = new Here(c.x, c.z);
			int top = h.top();
			c.set(c.minY, bedrock);
			c.fill(c.minY + 1, top, chalk);
			// Bands of contour stone through the chalk, like the lines on a chart.
			for (int y = c.minY + 2; y < top - 3; y++) {
				if (Math.floorMod(y * 2 + (int) (c.x * 0.1 + c.z * 0.15), 29) < 4) {
					c.set(y, contour);
				}
			}
			// Cool dry passages where two slow fields cross zero.
			for (int y = -48; y < top - 8; y += 5) {
				double a = Noise.at(seed ^ 41, c.x, y, c.z, 40), b = Noise.at(seed ^ 42, c.x, y, c.z, 40);
				if (Math.abs(a) < 0.07 && Math.abs(b) < 0.07) {
					c.fill(y, y + 3, air);
				}
			}
			switch (h.kind) {
				case 0 -> {
					c.fill(top - 3, top, sand);
					if (h.rocks && top > SEA) {
						c.set(top, Noise.at(seed ^ 6, c.x, c.z, 3) > 0 ? chalk : contour);
					}
					if (h.poolTo > top) {
						c.fill(top + 1, h.poolTo, water);
					}
				}
				case 1 -> {
					if (h.cliff || Noise.at(seed ^ 15, c.x, c.z, 18) > 0.5) {
						c.fill(top - 2, top, chalk);
					} else {
						c.fill(top - 3, top - 1, dirt);
						c.set(top, grass);
					}
				}
				case 2 -> {
					if (h.stack) {
						c.fill(top - 2, top, chalk);
					} else {
						c.fill(top - 3, top, sand);
					}
				}
				default -> {
					c.fill(top - 2, top, contour);
					c.set(top, h.line ? line : contour);
				}
			}
			if (top < SEA) {
				c.fill(top + 1, SEA, water);
			}
		}

		/** A deckchair lying on the ground: a footrest, a seat and a back that stands up, striped. */
		private void chair(Dresser d, int x, int y, int z) {
			int which = d.random.nextInt(4), k = d.random.nextInt(2);
			int dx = backs[which][0], dz = backs[which][1];
			BlockState rise = which == 0 ? stairS : which == 1 ? stairN : which == 2 ? stairE : stairW;
			d.set(x - dx, y, z - dz, slab);
			d.set(x - dx, y + 1, z - dz, k == 0 ? carpetB : carpetW);
			d.set(x, y, z, rise);
			d.set(x + dx, y, z + dz, k == 0 ? blueW : whiteW);
			d.set(x + dx, y + 1, z + dz, k == 0 ? whiteW : blueW);
		}

		/** A parasol: a pole and a canopy of eight wedges that droops at the rim. */
		private void parasol(Dresser d, int x, int y, int z) {
			d.post(x, y, z, 5, fence);
			for (int dx = -4; dx <= 4; dx++) {
				for (int dz = -4; dz <= 4; dz++) {
					double r = Math.hypot(dx, dz);
					if (r > 3.3) {
						continue;
					}
					int sector = (int) (((Math.atan2(dz, dx) + Math.PI) / (Math.PI * 2)) * 8) % 2;
					BlockState cloth = sector == 0 ? redW : whiteW;
					d.set(x + dx, y + 5, z + dz, cloth);
					if (r > 2.1) {
						d.set(x + dx, y + 4, z + dz, cloth);
					}
				}
			}
		}

		/** A sandcastle: a mound, four towers with a gap cut in the top of each, a keep and a flag. */
		private void castle(Dresser d, int x, int y, int z) {
			d.blob(x, y, z, 4.5, 1.6, 4.5, 0, false, sand);
			for (int i = 0; i < 4; i++) {
				int px = x + (i % 2 == 0 ? -3 : 3), pz = z + (i < 2 ? -3 : 3);
				d.post(px, y, pz, 4, sand);
				d.set(px + 1, y + 3, pz, air);
			}
			d.blob(x, y + 1, z, 1.8, 2.8, 1.8, 0, false, sand);
			d.set(x, y + 4, z, fence);
			d.set(x, y + 5, z, redW);
		}

		/** A kite stuck in the air on a pole with no wind to hold it: a striped diamond and a tail that hangs straight down. */
		private void kite(Dresser d, int x, int y, int z) {
			int height = d.range(18, 28);
			d.post(x, y, z, height, fence);
			BlockState[] cloth = {redW, whiteW, blueW, yellowW};
			for (int i = -2; i <= 2; i++) {
				for (int j = -4; j <= 4; j++) {
					if (Math.abs(i) / 2.5 + Math.abs(j) / 4.5 <= 1.0) {
						d.set(x + i, y + height + j, z + 1, cloth[(i >= 0 ? 0 : 2) + (j >= 0 ? 0 : 1)]);
					}
				}
			}
			for (int k = 1; k <= 9; k++) {
				d.set(x + (int) Math.round(Math.sin(k * 0.9) * 1.5), y + height - 4 - k, z + 1, k % 2 == 0 ? redW : whiteW);
			}
		}

		/** A letter laid flat on a terrace, as the high and low are written on a chart. */
		private void mark(Dresser d, int x, int y, int z, boolean high) {
			BlockState state = high ? blueC : redC;
			for (int i = 0; i < 7; i++) {
				d.set(x, y, z + i, state);
				if (high) {
					d.set(x + 4, y, z + i, state);
				}
			}
			for (int i = 0; i < 5; i++) {
				d.set(x + i, y, z + (high ? 3 : 6), state);
			}
		}

		/** Piers run out over the shallows along rows 150 blocks apart: planks on piles with a rail and a lantern every eighth block. */
		private void piers(Dresser d) {
			for (int row = Math.floorDiv(d.z0 - 17, 150); row <= Math.floorDiv(d.z0 + 32, 150); row++) {
				long hash = Noise.hash(seed ^ 51, row, 7);
				if (Noise.unit(hash) > 0.7) {
					continue;
				}
				int pz = row * 150 + 5 + (int) (Noise.unit(Noise.mix(hash)) * 140);
				if (pz < d.z0 - 17 || pz > d.z0 + 32) {
					continue;
				}
				for (int x = d.x0 - 15; x <= d.x0 + 30; x++) {
					int ground = surface(x, pz);
					if (ground > SEA + 4 || ground < SEA - 7) {
						continue;
					}
					for (int dz = -2; dz <= 2; dz++) {
						d.set(x, SEA + 3, pz + dz, plank);
					}
					for (int dz = -2; dz <= 2; dz += 4) {
						if (x % 4 == 0) {
							for (int y = ground + 1; y < SEA + 3; y++) {
								d.set(x, y, pz + dz, pile);
							}
						}
						d.set(x, SEA + 4, pz + dz, fence);
						if (x % 8 == 0) {
							d.set(x, SEA + 5, pz + dz, lantern);
						}
					}
				}
			}
		}

		@Override
		public void dress(Dresser d) {
			// Sands: chairs in ones and twos, windbreaks, parasols, castles that somebody has been patient with and lamps along the walk.
			d.scatter(0.7, 0, (x, y, z) -> chair(d, x, y, z));
			d.scatter(0.3, 0, (x, y, z) -> {
				boolean along = d.random.nextBoolean();
				int len = d.range(5, 9);
				for (int i = 0; i < len; i++) {
					int px = along ? x + i : x, pz = along ? z : z + i;
					boolean post = i % 4 == 0 || i == len - 1;
					for (int k = 0; k < 3; k++) {
						d.set(px, y + k, pz, post ? fence : i % 2 == 0 ? blueW : whiteW);
					}
					if (post) {
						d.set(px, y + 3, pz, fence);
						d.set(px, y - 1, pz, fence);
					}
				}
			});
			d.scatter(0.2, 0, (x, y, z) -> parasol(d, x, y, z));
			d.scatter(0.12, 0, (x, y, z) -> castle(d, x, y, z));
			d.scatter(0.18, 0, (x, y, z) -> {
				d.post(x, y, z, 4, wall);
				d.set(x, y + 4, z, lantern);
			});
			// Downs: kites on poles, hedges, chalk tors, flowers and the odd arch of chalk where the cliff has been worked through.
			d.scatter(0.12, 1, (x, y, z) -> kite(d, x, y, z));
			d.scatter(0.4, 1, (x, y, z) -> {
				boolean along = d.random.nextBoolean();
				for (int i = 0; i < 9; i++) {
					int px = along ? x + i : x, pz = along ? z : z + i;
					BlockState hedge = d.random.nextInt(5) == 0 ? bloom : leaves;
					d.set(px, y, pz, hedge);
					d.set(px, y + 1, pz, hedge);
				}
			});
			d.scatter(0.3, 1, (x, y, z) -> d.spike(x, y, z, d.range(1.2, 2.4), d.range(5, 12), d.range(-2.0, 2.0), d.range(-2.0, 2.0), chalk));
			d.scatter(0.07, 1, (x, y, z) -> d.arch(x, y, z, d.range(0.0, Math.PI), d.range(14.0, 22.0), d.range(9.0, 14.0), 2.2, chalk));
			d.scatter(1.8, 1, (x, y, z) -> {
				if (d.get(x, y - 1, z).equals(grass)) {
					BlockState[] flowers = {poppy, dandelion, cornflower, daisy};
					d.set(x, y, z, flowers[d.random.nextInt(4)]);
				}
			});
			d.scatter(0.06, 1, (x, y, z) -> chair(d, x, y, z));
			// Heights: a flag on a pole at the corner of a terrace, and now and then the high or the low in big letters.
			d.scatter(0.25, 3, (x, y, z) -> {
				d.post(x, y, z, 8, fence);
				for (int i = 1; i <= 3; i++) {
					for (int j = 0; j < 4 - i; j++) {
						d.set(x + i, y + 7 - j, z, j % 2 == 0 ? yellowW : redW);
					}
				}
			});
			d.scatter(0.04, 3, (x, y, z) -> mark(d, x, y, z, d.random.nextBoolean()));
			piers(d);
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("bright_sand", "Bright Sand", 0.6, 0, "Sand that has only ever been looked on kindly. The top is warm and so is the bottom.");
		kit.block("fair_chalk", "Fair Chalk", 1.3, 0, "White all the way through. Chalk should leave a mark. This does not.");
		kit.block("contour_stone", "Contour Stone", 1.5, 0, "Stone laid in rings. Each ring is one step in the pressure and every step is the same.");
		kit.block("deck_plank", "Promenade Plank", 1.0, 0, "Swept this morning. The morning was a while ago.");
		kit.ore("sunbleach", "Sunbleach", 0, -20, 150, 0, Items.GOLD_NUGGET, "Pale metal bleached by a noon that will not end. It is warm to hold.");
		kit.ore("cloudless", "Cloudless", 1, -40, 130, 0, Items.LAPIS_LAZULI, "A blue stone with nothing in it. Look through it and you can see very clearly that nothing is coming.");
		kit.ore("sunspot", "Sunspot", 2, -64, 60, 3, Items.GLOWSTONE_DUST, "Where the sun stood too long on one place. It is still hot and a little pleased with itself.");
		kit.ore("stormglass", "Stormglass", 3, -64, 0, 1, Items.AMETHYST_SHARD, "A crystal that was made to cloud before rain. It never has. It is the only grey thing for miles.");
		kit.part("sun_sticker", "Sun Sticker", Items.SUNFLOWER, "The felt sun that was pressed on the map at six. It has not come off since.");

		kit.armour("deckchair", "Deckchair", new String[] {"Sun Brim", "Canvas Windbreak", "Rolled Trousers", "Beach Sandals"}, 0x3F6FD0, 1.0,
				"Everything for a day that will not change. The hat is the right size for the sun.", DEFENSE, 35, HEALTH, 20)
			.two("Shade. +40 Defense and +25 Health.", DEFENSE, 40, HEALTH, 25)
			.four("Sit Down: while you crouch you have 160 more Defense and mend 2% of your health a second. It does not stop anybody hitting you.", INTELLIGENCE, 30)
			.always(player -> {
				if (player.isShiftKeyDown() && Acts.every(player, "deckchair_sit", 4)) {
					act.buff(player, "deckchair_sit", 3, DEFENSE, 160);
					long now = Tasks.tick();
					Long last = SAT.get(player.getUUID());
					if (last == null || now - last >= 20) {
						SAT.put(player.getUUID(), now);
						Acts.heal(player, 0.02);
					}
				}
			})
			.on(0, Kit.click("Tilt the Brim", 40, 14, "Catches the sun and throws it. Everything within eight blocks is blinded for three seconds and glows for six.", player -> {
				ServerLevel level = player.level();
				Gear.nearby(level, player.position(), 8, Gear.enemies(player)).forEach(each -> {
					Acts.effect(each, MobEffects.BLINDNESS, 3, 1);
					Acts.effect(each, MobEffects.GLOWING, 6, 1);
				});
				Sfx.circle(level, player.position().add(0, 1, 0), 8, ParticleTypes.END_ROD, 48);
				Acts.sound(player, "block.amethyst_block.resonate", 1.2, 1.6);
			})).winged().make();

		kit.gear("furled_brolly", "Furled Brolly", ItemKind.SWORD, true, "Never opened. It was bought in case.",
			List.of(Kit.click("Unfurl", 60, 9, "It opens with a bang. Everything within six blocks is thrown back and cut for 200. For four seconds you have 120 more Defense, in the shade of it.", player -> {
				act.blast(player, player.position(), SUN, 6, 8, 200, hit -> {
					hit.forEach(each -> {
						if (!Gear.resistsControl(each)) {
							Vec3 away = each.position().subtract(player.position()).normalize();
							each.setDeltaMovement(away.x * 1.1, 0.3, away.z * 1.1);
							each.needsSync = true;
						}
					});
					act.buff(player, "unfurl", 4, DEFENSE, 120);
					Sfx.burst(player.level(), player.position().add(0, 1, 0), ParticleTypes.CLOUD, 30, 0.3);
					Acts.sound(player, "item.firecharge.use", 1.2, 1.4);
				});
			})), DAMAGE, 205, STRENGTH, 85, CRIT_DAMAGE, 40, DEFENSE, 20);
		kit.gear("windsock_lance", "Windsock Lance", ItemKind.SPEAR, false, "It points where the wind is. The wind has not been anywhere for a long time. It points anyway.",
			List.of(Kit.click("Tailwind", 50, 7, "A gust fills the sock and carries you ten blocks the way you are looking. Everything you pass is cut for 280.", player -> {
				ServerLevel level = player.level();
				Vec3 eye = player.getEyePosition().add(0, -0.4, 0), end = eye.add(player.getLookAngle().scale(10));
				Gear.along(player, eye, end, 1.4).forEach(each -> act.strike(player, each, 280));
				Beam.fire(level, eye, end, new Beam.Options(CREAM, 0.3f, 8, true));
				Acts.leap(player, 2.2, 0.2);
				Acts.sound(player, "entity.breeze.wind_burst", 1.2, 1.3);
			})), DAMAGE, 180, STRENGTH, 85, SPEED, 12);
		kit.gear("kite_bow", "Kite Bow", ItemKind.BOW, false, "Strung with kite line. It would rather be up there.",
			List.of(Kit.swing("Send Up a Flare", 40, 8, "A flare goes up where you look, up to thirty blocks off. A second later it bursts. Everything within five blocks of it glows for six seconds and is cut for 230.", player -> {
				ServerLevel level = player.level();
				Vec3 at = Acts.aim(player, 30);
				Sfx.line(level, at, at.add(0, 14, 0), ParticleTypes.END_ROD, 0.6);
				Acts.sound(player, "entity.firework_rocket.launch", 1, 1.0);
				Telegraph.circle(level, at, 5, 20, SUN).onFire(() -> {
					Gear.nearby(level, at, 5, Gear.enemies(player)).forEach(each -> {
						act.strike(player, each, 230);
						Acts.effect(each, MobEffects.GLOWING, 6, 1);
					});
					Sfx.burst(level, at.add(0, 2, 0), ParticleTypes.FIREWORK, 30, 0.4);
					Acts.sound(level, at, "entity.firework_rocket.blast", 1.4, 1.0);
				});
			})), DAMAGE, 170, STRENGTH, 70, CRIT_CHANCE, 12);
		kit.gear("bucket_mace", "Bucket Mace", ItemKind.MACE, false, "A bucket of damp sand on a spade. One castle was made with it and then forgotten.",
			List.of(Kit.click("Tip the Bucket", 55, 8, "Slams five blocks in front of you for 240 and buries what it catches to the knees. They are 60% slower for four seconds.", player -> {
				Vec3 at = player.position().add(com.civilcraft.slayer.Kit.flat(player.getLookAngle()).scale(2.5));
				act.eruption(player, at, CREAM, 5, 10, 240, Blk.of("cc:bright_sand"), hit -> {
					hit.forEach(each -> Gear.slow(each, 60, 80));
					Acts.sound(player, "block.sand.break", 1.4, 0.7);
				});
			})), DAMAGE, 235, STRENGTH, 100, DEFENSE, 25);
		kit.gear("weather_pointer", "Weather Pointer", ItemKind.STAFF, false, "The stick that was used on the map. What it points at becomes the weather.",
			List.of(Kit.click("Chance of Showers", 70, 12, "Points at a spot up to 24 blocks off and a small cloud forms over it. For six seconds it rains in a five block circle. Enemies in it are cut for 40 and slowed by 40% twice a second.", player -> {
				ServerLevel level = player.level();
				Vec3 at = Acts.aim(player, 24);
				Acts.patch(player, at, BLUE, 5, 120, each -> {
					act.strike(player, each, 40);
					Gear.slow(each, 40, 20);
				});
				Tasks.Handle rain = Tasks.every(4, () -> {
					Sfx.burst(level, at.add(0, 5, 0), ParticleTypes.FALLING_WATER, 14, 0.6);
					Sfx.burst(level, at.add(0, 6, 0), ParticleTypes.CLOUD, 4, 0.2);
				});
				Tasks.later(120, rain::cancel);
				Acts.sound(player, "weather.rain", 1.0, 1.0);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "barometer_pick", "Barometer Pick", "Taps the rock and reads the pressure. It reads fine.",
			Kit.click("Read the Glass", 30, 20, "Taps the rock. The nearest ore of this world within sixteen blocks is named by the way it lies and how far off it is.", player -> {
				ServerLevel level = player.level();
				Set<net.minecraft.world.level.block.Block> ores = new HashSet<>();
				ores().forEach(ore -> ores.add(Blk.of("cc:" + ore.blockId()).getBlock()));
				BlockPos mid = player.blockPosition();
				BlockPos best = null;
				for (BlockPos each : BlockPos.betweenClosed(mid.offset(-16, -16, -16), mid.offset(16, 16, 16))) {
					if (ores.contains(level.getBlockState(each).getBlock()) && (best == null || each.distSqr(mid) < best.distSqr(mid))) {
						best = each.immutable();
					}
				}
				if (best == null) {
					Txt.actionBar(player, "&7The glass reads fine. There is nothing near.");
				} else {
					int dy = best.getY() - mid.getY();
					Txt.actionBar(player, "&bThe glass leans " + compass(best.getX() - mid.getX(), best.getZ() - mid.getZ()) + (dy > 3 ? " and up" : dy < -3 ? " and down" : "")
						+ ", about " + (int) Math.sqrt(best.distSqr(mid)) + " blocks.");
					Acts.sound(player, "block.note_block.bell", 1, 0.8 + Math.min(1.0, 16 / Math.max(4.0, Math.sqrt(best.distSqr(mid)))) * 0.6);
				}
			}));
		kit.tool(ItemKind.TOOL_AXE, "pier_axe", "Pier Axe", "Cuts planks that were laid to be walked on.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "castle_spade", "Castle Spade", "A small spade. The bucket is somewhere.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "beach_rake", "Beach Rake", "Combs the sand into lines. It does not matter how often.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "pier_rod", "Pier Rod", "Cast off the end of a pier. What bites comes up with sand in its mouth.", null, INTELLIGENCE, 20);

		kit.charm("cream_tin", "Cream Tin", Items.SNOWBALL, "Factor fifty and a little gone. Whoever used it was careful.",
			"While you can see the sky you have 70 more Defense.", player -> {
				if (player.level().canSeeSky(player.blockPosition())) {
					act.buff(player, "cream_tin", 1, DEFENSE, 70);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("pocket_glass", "Pocket Barometer", Items.CLOCK, "It reads fine. It has never read anything else.",
			"While you are above half health you are 25 faster.", player -> {
				if (Vitals.hp(player) > Vitals.maxHp(player) * 0.5) {
					act.buff(player, "pocket_glass", 1, SPEED, 25);
				}
			}, HEALTH, 25, STRENGTH, 15);
		kit.food("seaside_rock", "Stick of Rock", Items.SWEET_BERRIES, "Letters all the way through. They spell the name of a place that is not this one.", "Eat",
			"Heals 25% of your health and gives 40 more Speed for 20 seconds.", 25, player -> {
				Acts.heal(player, 0.25);
				act.buff(player, "seaside_rock", 20, SPEED, 40);
			}, "minecraft:sugar", 2, "minecraft:sweet_berries", 1);
		kit.food("warm_lemonade", "Warm Lemonade", Items.HONEY_BOTTLE, "Poured cold. Warm now. The sun stays on it.", "Drink",
			"Gives 60 more Intelligence and 30 more Defense for 30 seconds and puts you out if you are on fire.", 40, player -> {
				act.buff(player, "warm_lemonade", 30, INTELLIGENCE, 60, DEFENSE, 30);
				player.clearFire();
			}, "minecraft:glass_bottle", 1, "minecraft:sweet_berries", 1);
		kit.odd("folding_deckchair", "Folding Deckchair", Items.OAK_STAIRS, "Booked for the afternoon. The afternoon is long.",
			Kit.click("Sit Down for a Bit", 0, 45, "Sets a deckchair down where you stand. For twenty seconds you mend 4% of your health a second while you are within three blocks of it and nothing within ten blocks keeps its eye on you.", player -> {
				ServerLevel level = player.level();
				Vec3 at = player.position();
				Telegraph.circle(level, at, 3, 400, CREAM);
				Tasks.Handle rest = Tasks.every(20, () -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 3) {
						Acts.heal(player, 0.04);
						Sfx.burst(level, player.getEyePosition(), ParticleTypes.END_ROD, 4, 0.1);
					}
					for (LivingEntity each : Gear.nearby(level, at, 10, Gear.enemies(player))) {
						if (each instanceof Mob mob && mob.getTarget() == player) {
							mob.setTarget(null);
						}
					}
				});
				Tasks.later(400, rest::cancel);
				Acts.sound(player, "block.wool.place", 1, 0.8);
			}));

		creatures(kit);
		site("outlook_bandstand", "The Bandstand", 4, "outlook_deckchair", "outlook_deckchair", "outlook_kite");
		site("outlook_ice_cream_van", "The Ice Cream Van", 3, "outlook_kite", "outlook_deckchair", "outlook_deckchair");
		site("outlook_lido", "The Lido", 3, "outlook_deckchair", "outlook_kite", "outlook_kite");
		site("outlook_rock", "The Stick Of Rock", 3, "outlook_deckchair", "outlook_deckchair", "outlook_kite");
		kit.loot("outlook_bandstand", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("seaside_rock", 1, 3, 0.6), Loot.rare("cream_tin", 0.02));
		kit.loot("outlook_ice_cream_van", Loot.drop("minecraft:sugar", 3, 10, 0.8), Loot.drop("warm_lemonade", 1, 3, 0.6), Loot.rare("pocket_glass", 0.02));
		kit.loot("outlook_lido", Loot.drop("minecraft:glass_bottle", 2, 6, 0.6), Loot.drop("seaside_rock", 1, 2, 0.5), Loot.rare("folding_deckchair", 0.01));
		kit.loot("outlook_rock", Loot.drop("seaside_rock", 2, 5, 1.0), Loot.drop("minecraft:sugar", 3, 10, 0.7), Loot.rare("pocket_glass", 0.02));
		kit.loot("outlook_map_room", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("warm_lemonade", 2, 4, 0.8));
		// The three places the owner's new hooks will take: the subject, the thin point and the camp. Their chests ask for no more than these.
		kit.loot("outlook_forecast_kiosk", Loot.drop("minecraft:paper", 2, 6, 0.9), Loot.drop("seaside_rock", 1, 3, 0.7), Loot.rare("pocket_glass", 0.5));
		kit.loot("outlook_empty_station", Loot.drop("minecraft:paper", 1, 4, 0.8), Loot.drop("warm_lemonade", 1, 2, 0.5));
		kit.loot("outlook_post", Loot.drop("warm_lemonade", 1, 3, 0.9), Loot.drop("seaside_rock", 1, 2, 0.6), Loot.drop("minecraft:paper", 1, 4, 0.6));
	}

	private void creatures(Kit kit) {
		deckchair = kit.creature(MobType.define("outlook_deckchair", EntityTypes.ZOMBIE).name("Deckchair").hp(28).speed(0.95).every(50, mob -> {
			// It will not trouble anybody who has sat down, and when it is hurt it sets itself up again.
			if (mob.getTarget() instanceof ServerPlayer player && player.isShiftKeyDown()) {
				mob.setTarget(null);
			}
			if (mob.getHealth() < mob.getMaxHealth() * 0.5f) {
				mob.heal(mob.getMaxHealth() * 0.08f);
				Acts.sound(mob, "block.wool.place", 1.0, 0.8);
			}
		}), Look.suit("outlook_deckchair").withHead());
		kite = kit.creature(MobType.define("outlook_kite", EntityTypes.ALLAY).name("Kite").hp(16).every(100, mob -> {
			// It drifts towards the nearest bright spell on its own time. It has never been wrong about where one is.
			if (mob.level() instanceof ServerLevel level && level.getNearestPlayer(mob, 40) instanceof ServerPlayer player) {
				Day day = DAYS.get(player.getUUID());
				if (day != null && day.spot != null) {
					Vec3 to = day.spot.subtract(mob.position());
					mob.setDeltaMovement(mob.getDeltaMovement().add(to.normalize().scale(0.25)));
					level.sendParticles(ParticleTypes.END_ROD, mob.getX(), mob.getY() + 0.6, mob.getZ(), 4, 0.3, 0.2, 0.3, 0.0);
				}
			}
		}), null);
		MobType lifeguard = kit.creature(MobType.define("outlook_lifeguard", EntityTypes.VINDICATOR).name("Lifeguard").hp(44).speed(1.1).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:lead").every(60, mob -> {
				// It blows the whistle first. Whoever is still on the line when the float comes is pulled in to the lifeguard, politely.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 64 && player.distanceToSqr(mob) < 676) {
					Vec3 from = mob.position().add(0, 0.1, 0), to = player.position();
					Telegraph.line((ServerLevel) mob.level(), from, to, 1.5, 28, SUN).onFire(() -> {
						Vec3 line = to.subtract(from), rel = player.position().subtract(from);
						double t = Math.clamp(rel.dot(line) / Math.max(0.01, line.lengthSqr()), 0, 1);
						if (player.isAlive() && from.add(line.scale(t)).distanceTo(player.position()) < 1.3) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.08).knockback(0));
							Vec3 in = mob.position().subtract(player.position()).multiply(1, 0, 1).normalize();
							player.setDeltaMovement(in.x * 1.1, 0.3, in.z * 1.1);
							player.connection.send(new ClientboundSetEntityMotionPacket(player));
						}
					});
					Acts.sound(mob, "block.note_block.flute", 1.5, 1.9);
				}
			}), Look.suit("outlook_lifeguard").withHead());
		local(deckchair, 6);
		local(kite, 4);
		hunter(lifeguard);
		body = kit.creature(CopyBoss.body("outlook_presenter", "The Presenter", EntityTypes.ZOMBIE, 2.8), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new Presenter(this, level, centre, participants);
	}

	/**
	 * The Presenter: whoever stood in front of the weather map and gave the outlook. He has a sun for a head and a pointer. His
	 * spells fall where you stand and where the pointer says, his isobars close round you and leave a clear band between, a cold
	 * front marches across the floor and in the heat of the day the floor goes hot everywhere except under the three cool blue
	 * circles. None of it is meant. It is all a forecast and he is only reading it out.
	 */
	private static final class Presenter extends CopyBoss {
		Presenter(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("pocket_glass", 0.08), rare("folding_deckchair", 0.04));
			basicAttack(pct(9), 1.7);
			move(circles("Bright Spells", SUN, 3.2, 17, Blk.of("cc:bright_sand"), target -> {
				List<Vec3> spots = new ArrayList<>(round(target.position(), 5, 5.5, boss().getRandom().nextDouble() * 6));
				spots.add(target.position());
				return spots;
			}), 1.5, 9);
			move(isobars(), 1.8, 13);
			move(coldFront(), 1.6, 14);
			move(lanes("Jet Stream", BLUE, 2.4, 17, target -> {
				List<Vec3> ends = new ArrayList<>();
				for (Vec3 each : everyone()) {
					Vec3 out = com.civilcraft.slayer.Kit.flat(each.subtract(boss().position()));
					Vec3 side = new Vec3(-out.z, 0, out.x);
					ends.add(each.subtract(side.scale(26)));
					ends.add(each.add(side.scale(26)));
				}
				return ends;
			}), 1.4, 9);
			move(heatWave().fromPhase(2), 2.0, 22);
			phase(0.6, () -> {
				say("&eAnd now the outlook for the rest of the day.");
				call(deckchair, 2, 9);
			});
			phase(0.3, () -> {
				say("&6Fine. Still fine. Very fine.");
				call(kite, 2, 9);
			});
		}

		/** A bright core under whoever is marked and a ring further out, with a clear band between. The way to be safe is to be in the gap. */
		private Move isobars() {
			return Move.of("Isobars", (fight, target, windup) -> {
				Vec3 at = target.position();
				Telegraph core = Telegraph.circle(level(), at, 3.2, windup, SUN);
				Telegraph band = Telegraph.ring(level(), at, 6.8, 10.5, windup, BLUE);
				fight.mark(core, () -> fight.hit(core, pct(20), 0.5, at));
				fight.mark(band, () -> {
					fight.hit(band, pct(20), 0.5, at);
					Acts.sound(boss(), "block.bell.use", 2, 0.8);
				});
			});
		}

		/** Three columns of circles that go off one row after another across the floor. Run with the front, not against it. */
		private Move coldFront() {
			return Move.of("Cold Front", (fight, target, windup) -> {
				Vec3 mid = centre();
				double a = boss().getRandom().nextDouble() * Math.PI * 2;
				Vec3 way = new Vec3(Math.cos(a), 0, Math.sin(a)), side = new Vec3(-way.z, 0, way.x);
				for (int i = 0; i < 7; i++) {
					for (int row = -1; row <= 1; row++) {
						Vec3 at = mid.add(way.scale(-21 + i * 7)).add(side.scale(row * 8));
						if (at.distanceTo(mid) > 24) {
							continue;
						}
						Telegraph mark = Telegraph.circle(level(), at, 4, windup + i * 9, BLUE);
						fight.mark(mark, () -> {
							fight.hit(mark, pct(15), 0.5, at);
							Sfx.burst(level(), at.add(0, 1, 0), ParticleTypes.SNOWFLAKE, 10, 0.2);
						});
					}
				}
			});
		}

		/** The whole floor goes hot at once. Three cool circles are marked in blue and whoever stands in one is not touched. */
		private Move heatWave() {
			return Move.of("Heat Wave", (fight, target, windup) -> {
				List<Vec3> shade = round(centre(), 3, 11, boss().getRandom().nextDouble() * 6);
				for (Vec3 each : shade) {
					Telegraph.circle(level(), each, 3.5, windup, 0x7DD0FF);
				}
				Telegraph.ring(level(), boss().position(), 1, 30, windup, SUN);
				Acts.sound(boss(), "block.beacon.power_select", 3, 0.6);
				fight.after(windup, () -> {
					for (ServerPlayer player : fight.present()) {
						boolean cool = shade.stream().anyMatch(each -> each.distanceTo(player.position()) < 3.6);
						if (!cool && player.isAlive()) {
							Damage.deal(player, boss(), Hit.mob(pct(26)).knockback(0));
						}
					}
					Acts.sound(boss(), "entity.blaze.shoot", 3, 0.5);
				});
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState sun = Blk.of("yellow_concrete"), ray = Blk.of("orange_concrete"), suit = Blk.of("blue_concrete"), shirt = Blk.of("white_concrete"), tie = Blk.of("red_concrete"),
				board = Blk.of("light_blue_concrete"), cloud = Blk.of("white_wool"), dark = Blk.of("black_concrete"), wood = Blk.of("oak_planks"), glow = Blk.of("sea_lantern");
			Body man = Body.on(boss())
				.block(dark, -0.7, 0.2, 0.3, 1.1f, 0.4f, 1.8f).block(dark, 0.7, 0.2, 0.3, 1.1f, 0.4f, 1.8f)
				.block(suit, -0.7, 2.4, 0, 0.9f, 4.0f, 0.9f).block(suit, 0.7, 2.4, 0, 0.9f, 4.0f, 0.9f)
				.block(suit, 0, 6.6, 0, 3.0f, 4.0f, 1.8f).block(shirt, 0, 7.0, 0.95, 0.9f, 3.2f, 0.12f).block(tie, 0, 7.2, 1.05, 0.5f, 2.2f, 0.1f)
				.block(suit, -2.1, 6.9, 0, 0.9f, 3.0f, 0.9f).block(suit, 2.1, 7.4, 0.8, 0.9f, 0.9f, 2.0f)
				.block(wood, 2.1, 7.6, 3.6, 0.2f, 0.2f, 5.6f).block(tie, 2.1, 7.6, 6.5, 0.4f, 0.4f, 0.4f)
				.block(sun, 0, 10.8, 0, 3.0f, 3.0f, 0.8f).block(sun, 0, 10.8, 0, 2.2f, 3.6f, 0.7f).block(sun, 0, 10.8, 0, 3.6f, 2.2f, 0.7f)
				.block(ray, 0, 12.9, 0, 0.5f, 1.0f, 0.5f).block(ray, 0, 8.7, 0, 0.5f, 1.0f, 0.5f).block(ray, -2.4, 10.8, 0, 1.0f, 0.5f, 0.5f).block(ray, 2.4, 10.8, 0, 1.0f, 0.5f, 0.5f)
				.block(ray, -1.9, 12.3, 0, 0.6f, 0.6f, 0.5f).block(ray, 1.9, 12.3, 0, 0.6f, 0.6f, 0.5f).block(ray, -1.9, 9.3, 0, 0.6f, 0.6f, 0.5f).block(ray, 1.9, 9.3, 0, 0.6f, 0.6f, 0.5f)
				.block(dark, -0.65, 11.2, 0.42, 0.35f, 0.55f, 0.1f).block(dark, 0.65, 11.2, 0.42, 0.35f, 0.55f, 0.1f)
				.block(dark, 0, 10.2, 0.42, 1.4f, 0.2f, 0.1f).block(dark, -0.8, 10.4, 0.42, 0.25f, 0.25f, 0.1f).block(dark, 0.8, 10.4, 0.42, 0.25f, 0.25f, 0.1f)
				.block(board, 0, 7.6, -3.2, 7.6f, 7.2f, 0.4f).block(wood, -3.9, 4.0, -3.2, 0.3f, 8.0f, 0.3f).block(wood, 3.9, 4.0, -3.2, 0.3f, 8.0f, 0.3f)
				.block(cloud, -1.8, 9.0, -2.95, 1.8f, 0.9f, 0.3f).block(cloud, -1.2, 9.5, -2.95, 1.0f, 0.8f, 0.3f).block(cloud, 2.0, 6.0, -2.95, 1.9f, 0.9f, 0.3f)
				.block(sun, -2.2, 5.8, -2.95, 1.1f, 1.1f, 0.3f).block(glow, 2.4, 9.4, -2.95, 0.8f, 0.8f, 0.3f);
			man.start();
			onCleanup(man::stop);
		}
	}
}
