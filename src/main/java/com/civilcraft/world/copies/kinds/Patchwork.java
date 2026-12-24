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
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy A9, Patchwork. Subject: one quilt, half made, maker not named. Square fields of different cloth with stitched hedges between
 * them, hills folded like blankets and striped like them, moors of giant buttons with four holes each, and woods of spools and
 * bobbins. One seam of thread runs across everything for miles. Every cloth does something for whoever stands on it.
 */
public final class Patchwork extends Copy {
	private static final String[] PARTS = {"square_fields", "folded_hills", "button_moor", "bobbin_wood"};
	private static final int THREAD = 0xE8DCC0;
	private static final int RUST = 0xC9694B;
	private static final int TEAL = 0x3C8A86;
	private static final String[] FIELDS = {"red_wool", "orange_wool", "blue_wool", "light_blue_wool", "green_wool", "lime_wool", "purple_wool", "magenta_wool", "white_wool", "yellow_wool",
		"light_gray_wool", "pink_wool"};
	private static final String[] STRIPES = {"white_wool", "red_wool", "white_wool", "blue_wool", "yellow_wool", "white_wool"};
	private static final Map<UUID, Long> FIELD_OF = new HashMap<>();
	private static final Map<LivingEntity, Long> PINNED = new HashMap<>();
	private static Map<Block, Integer> weaves;
	private static Acts acts;
	private static MobType patchling;
	private static MobType pincushion;
	private static MobType body;

	public Patchwork() {
		super(Letter.A, 9, "Patchwork", 0xC9694B);
	}

	@Override
	public String subject() {
		return "one quilt, half made, maker not named";
	}

	@Override
	public String subjectPlace() {
		return "patchwork_first_quilt";
	}

	@Override
	public String thinPointPlace() {
		return "patchwork_worn_patch";
	}

	@Override
	public String postPlace() {
		return "patchwork_mending_post";
	}

	/** What a cloth gives: 1 flannel, 2 denim, 3 gingham, 4 velvet, 0 nothing. */
	private static int weave(BlockState state) {
		if (weaves == null) {
			Map<Block, Integer> map = new HashMap<>();
			for (String name : new String[] {"red_wool", "orange_wool", "cc:flannel_patch"}) {
				map.put(Blk.of(name).getBlock(), 1);
			}
			for (String name : new String[] {"blue_wool", "light_blue_wool", "cc:denim_patch"}) {
				map.put(Blk.of(name).getBlock(), 2);
			}
			for (String name : new String[] {"green_wool", "lime_wool"}) {
				map.put(Blk.of(name).getBlock(), 3);
			}
			for (String name : new String[] {"purple_wool", "magenta_wool"}) {
				map.put(Blk.of(name).getBlock(), 4);
			}
			weaves = map;
		}
		return weaves.getOrDefault(state.getBlock(), 0);
	}

	private static void giveWeave(ServerPlayer player, int weave, String key) {
		switch (weave) {
			case 1 -> acts.buff(player, key, 2.5, DEFENSE, 60);
			case 2 -> acts.buff(player, key, 2.5, STRENGTH, 40);
			case 3 -> acts.buff(player, key, 2.5, SPEED, 20);
			case 4 -> acts.buff(player, key, 2.5, INTELLIGENCE, 50);
			default -> {
			}
		}
	}

	private static int weaveUnder(ServerPlayer player) {
		return player.onGround() ? weave(player.level().getBlockState(player.blockPosition().below())) : 0;
	}

	@Override
	public String arrival() {
		return "Reading: soft. Something has been sewn here and the thread is still in.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:wadding", "cc:flannel_patch", "cc:denim_patch");
	}

	@Override
	public String bossPlace() {
		return "patchwork_cutting_floor";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Cloth(seed);
	}

	/**
	 * What only this copy does: each cloth gives its gift to whoever stands on it. The three wrong moments are small and nobody says
	 * why. A snip behind you whenever you cross from one field into the next. Every twelve minutes the whole copy hears one long pull of
	 * a needle. Now and then a single thread is drawn across the sky and not tied off.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		int w = weaveUnder(player);
		if (w > 0) {
			giveWeave(player, w, "patch_field");
		}
		long cell = Math.floorDiv(player.blockPosition().getX(), 40) * 100003L + Math.floorDiv(player.blockPosition().getZ(), 40);
		Long was = FIELD_OF.put(player.getUUID(), cell);
		if (was != null && was != cell) {
			Vec3 behind = player.position().subtract(Vec3.directionFromRotation(0, player.getYRot()).scale(3));
			Acts.sound(level, behind, "entity.sheep.shear", 0.35, 1.5);
		}
		if (level.getGameTime() % 14400 < 40) {
			Acts.sound(player, "block.wool.hit", 0.6, 0.5);
		}
		if (level.getRandom().nextInt(500) == 0) {
			Vec3 from = player.position().add(-60, 28, -20), to = player.position().add(60, 28, -20);
			Sfx.line(level, from, to, ParticleTypes.END_ROD, 1.0);
		}
	}

	/**
	 * Four kinds of ground in cells about 230 blocks across. Fields are squares of forty blocks, each at its own height in its own cloth
	 * with a hedge along every edge. Hills are pleats of one folding blanket, striped. The moor has buttons lying in it, each with four
	 * holes. The wood is low and soft under spools. One seam of thread runs through all of them.
	 */
	private static final class Cloth extends Land {
		private static final int BASE = 80;
		private final double sx, sz, cx, cz;
		private final BlockState[] wool = new BlockState[FIELDS.length];
		private final BlockState[] stripe = new BlockState[STRIPES.length];
		private final BlockState wadding = b("cc:wadding"), flannel = b("cc:flannel_patch"), denim = b("cc:denim_patch"), thread = b("cc:hem_thread"), bed = b("bedrock"),
			moss = b("moss_block"), hedge = b("green_wool"), felt = b("light_gray_wool"), felt2 = b("gray_wool"), dark = b("black_wool"), brown = b("brown_wool"),
			oak = b("stripped_oak_log[axis=y]"), flange = b("birch_planks"), bars = b("iron_bars"), air = b("air"), head = b("white_concrete"), knot = b("red_wool");

		Cloth(long seed) {
			super(seed);
			double a = Noise.unit(Noise.hash(seed, 9, 1)) * Math.PI * 2;
			sx = Math.cos(a);
			sz = Math.sin(a);
			double d = a + Math.PI / 2;
			cx = Math.cos(d);
			cz = Math.sin(d);
			for (int i = 0; i < wool.length; i++) {
				wool[i] = b(FIELDS[i]);
			}
			for (int i = 0; i < stripe.length; i++) {
				stripe[i] = b(STRIPES[i]);
			}
		}

		@Override
		public int seaLevel() {
			return BASE - 3;
		}

		private final class Here {
			int kind;
			double blend;
			double h;
			int field;
			boolean hedge;
			boolean seam;
			double along;
			int stripe = -1;
			int button = -1;
			int hole;

			Here(int x, int z) {
				Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 230);
				kind = (int) (cell.roll(1) * 4);
				blend = Noise.step(2, 46, cell.edge());
				double base = BASE + 4 * Noise.layers(seed ^ 2, x, z, 300, 3);
				double own;
				switch (kind) {
					case 0 -> {
						int fx = Math.floorDiv(x, 40), fz = Math.floorDiv(z, 40);
						long roll = Noise.hash(seed ^ 3, fx, fz);
						field = (int) Math.floorMod(roll, (long) FIELDS.length);
						int mx = Math.floorMod(x, 40), mz = Math.floorMod(z, 40);
						int edge = Math.min(Math.min(mx, 39 - mx), Math.min(mz, 39 - mz));
						own = BASE - 3 + Math.floorMod(roll >> 8, 4L) * 2;
						if (edge <= 1) {
							hedge = true;
							own += 3;
						}
						along = x * cx + z * cz;
					}
					case 1 -> {
						double u = x * sx + z * sz;
						double s = u / 64.0 + 0.4 * Noise.at(seed ^ 6, x, z, 160);
						s -= Math.floor(s);
						double prof = s < 0.5 ? s * 2 : 2 - s * 2;
						prof = prof * prof * (3 - 2 * prof);
						double amp = 14 + 18 * (0.5 + 0.5 * Noise.at(seed ^ 7, x, z, 200));
						own = BASE + 6 + amp * prof;
						stripe = Math.floorMod((int) Math.floor(u / 9.0), STRIPES.length);
					}
					case 2 -> {
						own = BASE - 2 + 2 * Noise.layers(seed ^ 8, x, z, 60, 2);
						Noise.Cell btn = Noise.cell(seed ^ 22, x, z, 72);
						double r = 14 + btn.roll(2) * 8, t = btn.distance() / r;
						if (t < 1.0 && blend > 0.4) {
							button = (int) (btn.roll(3) * FIELDS.length);
							double top = BASE + 8;
							own = t > 0.8 ? top + 2 : top;
							double dx = x - btn.x(), dz = z - btn.z();
							for (int sxn = -1; sxn <= 1; sxn += 2) {
								for (int szn = -1; szn <= 1; szn += 2) {
									if (Math.hypot(dx - sxn * 3, dz - szn * 3) < 1.7) {
										hole = 1;
										own = top - 4;
									}
								}
							}
						}
					}
					default -> own = base + 3 + 7 * Noise.layers(seed ^ 21, x, z, 90, 3);
				}
				h = Noise.mix(base, own, blend);
				double u = x * sx + z * sz + 140 * Noise.at(seed ^ 9, x, z, 500);
				long m = Math.floorMod((long) Math.floor(u), 700L);
				seam = Math.min(m, 700 - m) < 1.6;
				if (seam) {
					along = -x * sz + z * sx;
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
			return (int) (Noise.cell(seed ^ 1, x, z, 230).roll(1) * 4);
		}

		@Override
		public void column(Column c) {
			Here h = new Here(c.x, c.z);
			int top = h.top();
			c.set(c.minY, bed);
			c.fill(c.minY + 1, top, wadding);
			for (int y = c.minY + 2; y < top - 3; y++) {
				if (Math.floorMod((y >> 2) + (int) Math.floor(c.x / 17.0) + (int) Math.floor(c.z / 23.0), 5) == 0) {
					c.set(y, Math.floorMod(y, 2) == 0 ? flannel : denim);
				}
			}
			for (int y = -52; y < top - 8; y += 4) {
				double a = Noise.at(seed ^ 31, c.x, y, c.z, 40), b2 = Noise.at(seed ^ 32, c.x, y, c.z, 40);
				if (Math.abs(a) < 0.06 && Math.abs(b2) < 0.06 || y < 12 && Noise.at(seed ^ 34, c.x, y, c.z, 60) > 0.55) {
					c.fill(y, y + 3, air);
				}
			}
			switch (h.kind) {
				case 0 -> {
					if (h.hedge) {
						c.fill(top - 2, top, moss);
						c.set(top, Math.floorMod((int) Math.floor(h.along), 4) < 2 ? thread : hedge);
					} else {
						c.fill(top - 3, top - 1, Math.floorMod(h.field, 2) == 0 ? flannel : denim);
						c.set(top - 1, wool[h.field]);
						c.set(top, wool[h.field]);
					}
				}
				case 1 -> {
					c.fill(top - 3, top, wool[(h.stripe * 3) % wool.length]);
					c.set(top, stripe[h.stripe]);
				}
				case 2 -> {
					if (h.button >= 0) {
						c.fill(top - 2, top, wool[h.button]);
						c.set(top, h.hole > 0 ? dark : wool[h.button]);
					} else {
						c.set(top, Noise.at(seed ^ 41, c.x, c.z, 11) > 0.1 ? felt : felt2);
					}
				}
				default -> {
					c.fill(top - 2, top, moss);
					c.set(top, Noise.at(seed ^ 42, c.x, c.z, 13) > 0.2 ? hedge : brown);
				}
			}
			if (h.seam) {
				c.set(top, Math.floorMod((int) Math.floor(h.along), 4) < 2 ? thread : c.get(top));
			}
		}

		@Override
		public void dress(Dresser d) {
			// Fields: pins stuck upright in the cloth, a few leaning, and arches of yarn.
			d.scatter(0.5, 0, (x, y, z) -> d.spike(x, y, z, 0.6, d.range(8, 18), d.range(-3.0, 3.0), d.range(-3.0, 3.0), bars));
			d.scatter(0.05, 0, (x, y, z) -> d.arch(x, y, z, d.range(0.0, Math.PI), d.range(14.0, 22.0), d.range(8.0, 14.0), 1.5, wool[d.random.nextInt(wool.length)]));
			// Hills: darning needles leaned against the folds.
			d.scatter(0.3, 1, (x, y, z) -> d.spike(x, y, z, 0.7, d.range(18, 32), d.range(-5.0, 5.0), d.range(-5.0, 5.0), bars));
			// Moor: knots of thread, heaped round and round.
			d.scatter(0.25, 2, (x, y, z) -> {
				BlockState yarn = wool[d.random.nextInt(wool.length)];
				for (int i = 0; i < 4; i++) {
					d.disc(x, y + i, z, 3.6 - i * 0.8, true, yarn);
				}
				d.set(x, y + 4, z, knot);
			});
			// Wood: spools for trees, wound with thread between two flanges, and ribbons slung from one to the next.
			d.scatter(0.3, 3, (x, y, z) -> {
				if (d.get(x, y - 1, z).isAir()) {
					return;
				}
				int height = d.range(12, 30);
				double r = d.range(2.5, 4.0);
				BlockState yarn = wool[d.random.nextInt(wool.length)];
				d.post(x, y, z, height, oak);
				d.disc(x, y, z, r + 1, false, flange);
				d.disc(x, y + height, z, r + 1, false, flange);
				for (int i = 1; i < height; i++) {
					d.disc(x, y + i, z, r, false, i % 5 == 0 ? thread : yarn);
				}
			});
			d.scatter(0.5, 3, (x, y, z) -> {
				double px = x, py = y + 1, pz = z;
				BlockState lay = wool[d.random.nextInt(wool.length)];
				double phase = d.range(0.0, 6.0);
				for (int i = 1; i <= 6; i++) {
					double nx = x + sx * i * 3 + -sz * Math.sin(phase + i) * 2, nz = z + sz * i * 3 + sx * Math.sin(phase + i) * 2, ny = y + 1 + Math.sin(i * 0.7 + phase) * 1.5 + i * 0.5;
					d.beam(px, py, pz, nx, ny, nz, 0.5, 0.5, lay);
					px = nx;
					py = ny;
					pz = nz;
				}
			});
			d.scatter(0.6, 3, (x, y, z) -> d.spike(x, y, z, 0.8, d.range(4, 9), d.range(-1.0, 1.0), d.range(-1.0, 1.0), head));
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("flannel_patch", "Flannel Patch", 0.8, 0, "Brushed soft and warm to the touch. It has never been washed and never will be.");
		kit.block("denim_patch", "Denim Patch", 1.2, 0, "Hard wearing. It wore a hole in the pocket of whoever carried it.");
		kit.block("wadding", "Wadding", 0.6, 0, "Stuffing. It fills the gaps between the layers and is the only honest part of the quilt.");
		kit.block("hem_thread", "Hem Thread", 1.0, 1, "A turned edge, stitched down. Nothing under it is ever seen.");
		kit.ore("thimble_tin", "Thimble Tin", 0, -20, 140, 0, Items.IRON_NUGGET, "Soft grey metal that takes a dent from a finger. It has taken a great many.");
		kit.ore("selvage", "Selvage", 1, -40, 120, 0, Items.COPPER_INGOT, "The edge that does not fray. It was woven that way on purpose and it knows.");
		kit.ore("buttonstone", "Buttonstone", 2, -64, 60, 1, Items.AMETHYST_SHARD, "Round, with four holes. Somebody lost them all in the same place.");
		kit.ore("goldwork", "Goldwork", 3, -64, 0, 2, Items.GOLD_NUGGET, "Embroidery thread, but the metal kind. It was used for the good parts and the good parts are gone.");
		kit.part("last_square", "The Last Square", Items.CARPET.white(), "Cut to fit and never sewn in. It is blank on both sides and fits nowhere else.");

		kit.armour("eiderdown", "Eiderdown", new String[] {"Tea Cosy", "Bedroll Plate", "Bolster Greaves", "Slippers"}, 0xC9694B, 1.0,
				"Quilted squares with a bedroll slung across. It is very warm and nobody has ever looked fierce in it.", HEALTH, 40, DEFENSE, 10)
			.two("Padded. +60 Health and +20 Defense.", HEALTH, 60, DEFENSE, 20)
			.four("Tucked In: the gift of the cloth you stand on is doubled. +40 Defense.", DEFENSE, 40)
			.always(player -> {
				if (Acts.every(player, "eiderdown_cloth", 10) && Gear.setForm(player, "eiderdown") > 0) {
					int w = weaveUnder(player);
					if (w > 0) {
						giveWeave(player, w, "eiderdown_extra");
					}
				}
			}).winged().make();

		kit.gear("cutting_shears", "Cutting Shears", ItemKind.SWORD, true, "Held open. They have never been closed on anything that stayed in one piece.",
			List.of(Kit.click("Snip", 55, 9, "Two cuts cross seven blocks ahead of you, each 14 blocks long. Each cuts for 190, so whatever stands where they cross is cut twice.", player -> {
				ServerLevel level = player.level();
				Vec3 look = com.civilcraft.slayer.Kit.flat(player.getLookAngle()).normalize(), side = new Vec3(-look.z, 0, look.x);
				Vec3 mid = player.getEyePosition().add(0, -0.5, 0).add(look.scale(7));
				for (int sign = -1; sign <= 1; sign += 2) {
					Vec3 way = look.add(side.scale(sign)).normalize();
					Vec3 from = mid.subtract(way.scale(7)), to = mid.add(way.scale(7));
					Gear.along(player, from, to, 1.2).forEach(each -> act.strike(player, each, 190));
					Beam.fire(level, from, to, new Beam.Options(THREAD, 0.2f, 8, true));
				}
				Acts.sound(player, "entity.sheep.shear", 1.2, 0.8);
			})), DAMAGE, 200, STRENGTH, 85, CRIT_DAMAGE, 45, CRIT_CHANCE, 8);
		kit.gear("darning_spear", "Darning Spear", ItemKind.SPEAR, false, "A needle for the biggest holes. The thread is still in it from the last one.",
			List.of(Kit.click("Thread the Needle", 50, 8, "A lane 18 blocks long cuts for 300 and draws everything in it in to you.", player -> {
				ServerLevel level = player.level();
				Vec3 eye = player.getEyePosition().add(0, -0.4, 0), look = player.getLookAngle(), end = eye.add(look.scale(18));
				Gear.along(player, eye, end, 1.1).forEach(each -> {
					act.strike(player, each, 300);
					if (!Gear.resistsControl(each)) {
						Vec3 in = player.position().subtract(each.position()).multiply(1, 0, 1).normalize();
						each.setDeltaMovement(in.x * 1.3, 0.2, in.z * 1.3);
						each.needsSync = true;
					}
				});
				Beam.fire(level, eye, end, new Beam.Options(RUST, 0.15f, 10, true));
				Acts.sound(player, "item.trident.throw", 1, 1.6);
			})), DAMAGE, 176, STRENGTH, 85, SPEED, 10);
		kit.gear("pin_bow", "Pin Bow", ItemKind.BOW, false, "Every arrow is a long pin. It does not hurt more. It only makes you stay.",
			List.of(Kit.onHit("Pinned", 0, "A struck enemy is pinned and slowed hard for two seconds. Hit it again while it is pinned and it is cut for 150 more.", (player, target) -> {
				long now = Tasks.tick();
				PINNED.values().removeIf(until -> until < now);
				Long until = PINNED.get(target);
				PINNED.put(target, now + 40);
				Acts.effect(target, MobEffects.SLOWNESS, 2, 5);
				Sfx.burst(player.level(), target.getEyePosition(), ParticleTypes.CRIT, 4, 0.3);
				if (until != null) {
					act.strike(player, target, 150);
				}
			})), DAMAGE, 170, STRENGTH, 75, CRIT_CHANCE, 12);
		kit.gear("thimble_maul", "Thimble Maul", ItemKind.MACE, false, "A thimble the size of a bucket. It is for pushing, and for what is behind the push.",
			List.of(Kit.click("Thimble Drop", 55, 8, "Slams the ground five blocks round for 230 and slows everything caught for three seconds. You are padded: 80 more Defense for six seconds.", player -> {
				Vec3 at = player.position().add(com.civilcraft.slayer.Kit.flat(player.getLookAngle()).scale(2.5));
				act.blast(player, at, TEAL, 5, 10, 230, hit -> {
					hit.forEach(each -> Acts.effect(each, MobEffects.SLOWNESS, 3, 2));
					act.buff(player, "thimble_drop", 6, DEFENSE, 80);
					Acts.sound(player, "block.anvil.land", 0.8, 1.6);
				});
			})), DAMAGE, 236, STRENGTH, 100, DEFENSE, 25);
		kit.gear("bobbin_staff", "Bobbin Staff", ItemKind.STAFF, false, "The thread comes off the spool by itself. It always knows where it is going.",
			List.of(Kit.click("Unwind", 70, 10, "Three threads leave the spool for the three nearest enemies within 20 blocks. Each cuts for 150 and slows its enemy for four seconds.", player -> {
				ServerLevel level = player.level();
				Vec3 from = player.getEyePosition().add(0, -0.3, 0);
				List<LivingEntity> near = new ArrayList<>(Gear.nearby(level, player.position(), 20, Gear.enemies(player)));
				near.sort((a, b2) -> Double.compare(a.distanceToSqr(player), b2.distanceToSqr(player)));
				for (int i = 0; i < Math.min(3, near.size()); i++) {
					LivingEntity each = near.get(i);
					act.strike(player, each, 150);
					Acts.effect(each, MobEffects.SLOWNESS, 4, 3);
					Beam.fire(level, from, each.getBoundingBox().getCenter(), new Beam.Options(THREAD, 0.08f, 12, false));
				}
				Acts.sound(player, "block.wool.break", 1, 1.4);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "pinning_pick", "Pinning Pick", "It marks the place first and breaks it second.",
			Kit.click("Run a Thread", 30, 20, "Draws a line of light to the nearest ore of this world within 24 blocks.", player -> {
				ServerLevel level = player.level();
				Set<Block> ores = new HashSet<>();
				ores().forEach(ore -> ores.add(Blk.of("cc:" + ore.blockId()).getBlock()));
				BlockPos mid = player.blockPosition(), best = null;
				for (BlockPos each : BlockPos.betweenClosed(mid.offset(-24, -24, -24), mid.offset(24, 24, 24))) {
					if (ores.contains(level.getBlockState(each).getBlock()) && (best == null || each.distSqr(mid) < best.distSqr(mid))) {
						best = each.immutable();
					}
				}
				if (best != null) {
					Sfx.line(level, player.getEyePosition().add(0, -0.5, 0), Vec3.atCenterOf(best), ParticleTypes.END_ROD, 0.5);
					Acts.sound(player, "block.wool.place", 1, 1.6);
				}
			}));
		kit.tool(ItemKind.TOOL_AXE, "pinking_axe", "Pinking Axe", "Cuts a zigzag edge so the wood does not fray.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "batting_scoop", "Batting Scoop", "For lifting stuffing out of the ground, and for putting it back.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "stitch_hoe", "Stitch Hoe", "Each row is a line of running stitch.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "sewing_rod", "Sewing Rod", "The line is thread and the hook is a needle. What bites is mended before it comes up.", null, INTELLIGENCE, 20);

		kit.charm("silver_thimble", "Silver Thimble", Items.IRON_NUGGET, "Worn on one finger by whoever pushed hardest. It has a small dent for each time.",
			"While you stand still you have 100 more Defense.", player -> {
				if (player.getDeltaMovement().horizontalDistanceSqr() < 0.0004) {
					act.buff(player, "silver_thimble", 1, DEFENSE, 100);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("safety_pin", "Safety Pin", Items.IRON_INGOT, "It holds. That is all it was ever asked to do and it has done it without complaint.",
			"Below 40% health you have 60 more Defense and 20 more Speed.", player -> {
				if (Vitals.hp(player) < Vitals.maxHp(player) * 0.4) {
					act.buff(player, "safety_pin", 1, DEFENSE, 60, SPEED, 20);
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("tea_cake", "Tea Cake", Items.COOKIE, "Dry, plain and the right amount of sweet. It was left for whoever came in.", "Eat", "Heals 25% of your health and gives 40 more Defense for 20 seconds.", 25, player -> {
			Acts.heal(player, 0.25);
			act.buff(player, "tea_cake", 20, DEFENSE, 40);
		}, "minecraft:wheat", 2, "minecraft:sugar", 1);
		kit.food("quilters_jam", "Quilter's Jam", Items.HONEY_BOTTLE, "Plum, in a jar with a square of cloth tied over the top. The cloth is from the quilt.", "Eat",
			"Gives 30 more Speed and 40 more Intelligence for 30 seconds.", 40, player -> act.buff(player, "quilters_jam", 30, SPEED, 30, INTELLIGENCE, 40),
			"minecraft:sweet_berries", 2, "minecraft:glass_bottle", 1);
		kit.odd("tape_measure", "Tape Measure", Items.CLOCK, "It reads the same whichever end you pull. It has always been right about the length.",
			Kit.click("Measure Twice", 0, 30, "A line 24 blocks long cuts everything on it for 120. Whatever stands furthest along it is cut for 400.", player -> {
				ServerLevel level = player.level();
				Vec3 eye = player.getEyePosition().add(0, -0.4, 0), look = player.getLookAngle(), end = eye.add(look.scale(24));
				List<LivingEntity> hit = Gear.along(player, eye, end, 1.0);
				LivingEntity far = null;
				for (LivingEntity each : hit) {
					act.strike(player, each, 120);
					if (far == null || each.distanceToSqr(player) > far.distanceToSqr(player)) {
						far = each;
					}
				}
				if (far != null) {
					act.strike(player, far, 400);
				}
				Beam.fire(level, eye, end, new Beam.Options(0xD8A83A, 0.12f, 12, true));
				Acts.sound(player, "item.armor.equip_chain", 1, 1.8);
			}));

		creatures(kit);
		site("patchwork_scrap_cottage", "The Scrap Cottage", 4, "patchwork_patchling", "patchwork_patchling", "patchwork_pincushion");
		site("patchwork_thimble_tower", "The Thimble", 3, "patchwork_pincushion", "patchwork_patchling");
		site("patchwork_safety_pin", "The Safety Pin", 3, "patchwork_patchling", "patchwork_pincushion", "patchwork_patchling");
		kit.loot("patchwork_scrap_cottage", Loot.drop("minecraft:string", 3, 9, 0.8), Loot.drop("tea_cake", 1, 3, 0.6), Loot.rare("silver_thimble", 0.02));
		kit.loot("patchwork_thimble_tower", Loot.drop("minecraft:iron_ingot", 3, 9, 0.6), Loot.drop("quilters_jam", 1, 2, 0.5), Loot.rare("safety_pin", 0.02), Loot.rare("tape_measure", 0.01));
		kit.loot("patchwork_safety_pin", Loot.drop("minecraft:string", 3, 9, 0.8), Loot.drop("minecraft:iron_nugget", 4, 16, 0.7), Loot.drop("tea_cake", 1, 2, 0.5), Loot.rare("safety_pin", 0.03));
		kit.loot("patchwork_cutting_floor", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("tea_cake", 2, 4, 0.8));
		// The three places every copy has from 2.0. Nothing hooks them up yet, but their chests are ready.
		kit.loot("patchwork_first_quilt", Loot.drop("tea_cake", 2, 5, 1.0), Loot.drop("minecraft:string", 4, 12, 0.9), Loot.drop("quilters_jam", 1, 2, 0.6));
		kit.loot("patchwork_worn_patch", Loot.drop("minecraft:string", 2, 8, 0.8), Loot.drop("division_scrap", 1, 3, 0.4));
		kit.loot("patchwork_mending_post", Loot.drop("minecraft:string", 3, 9, 0.8), Loot.drop("tea_cake", 1, 3, 0.7), Loot.drop("minecraft:white_wool", 4, 12, 0.7));
	}

	private void creatures(Kit kit) {
		patchling = kit.creature(MobType.define("patchwork_patchling", EntityTypes.ZOMBIE).name("Patchling").hp(20).speed(0.95).every(100, mob -> {
			// It ties your laces together. It does it very gently and then looks pleased.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 9) {
				Acts.effect(player, MobEffects.SLOWNESS, 2, 0);
				Acts.sound(mob, "block.wool.place", 1, 1.2);
			}
		}), Look.suit("patchwork_patchling").withHead());
		pincushion = kit.creature(MobType.define("patchwork_pincushion", EntityTypes.STRAY).name("Pincushion").hp(24).equip(EquipmentSlot.MAINHAND, "minecraft:bow").every(70, mob -> {
			// It pricks. The pins show a moment before they go, in a ring round it, and nothing happens right beside it.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 400) {
				Vec3 at = mob.position();
				Telegraph.ring((ServerLevel) mob.level(), at, 2, 5, 30, RUST).onFire(() -> {
					double d = player.position().distanceTo(at);
					if (player.isAlive() && d >= 2 && d <= 5) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.08).knockback(0));
					}
				});
				Acts.sound(mob, "block.amethyst_cluster.hit", 1, 1.6);
			}
		}), Look.suit("patchwork_pincushion").withHead());
		MobType ripper = kit.creature(MobType.define("patchwork_ripper", EntityTypes.VINDICATOR).name("Seam Ripper").hp(40).speed(1.1).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:iron_sword").every(40, mob -> {
				// It undoes. A red line is drawn first. Whoever is still on it when it is pulled gets the point.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 36 && player.distanceToSqr(mob) < 900) {
					Vec3 from = mob.position().add(0, 0.1, 0), to = player.position();
					Telegraph.line((ServerLevel) mob.level(), from, to, 1.6, 24, RUST).onFire(() -> {
						Vec3 line = to.subtract(from), rel = player.position().subtract(from);
						double t = Math.clamp(rel.dot(line) / Math.max(0.01, line.lengthSqr()), 0, 1);
						if (player.isAlive() && from.add(line.scale(t)).distanceTo(player.position()) < 1.3) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.1).knockback(0));
						}
						mob.setDeltaMovement(line.normalize().scale(1.1).add(0, 0.2, 0));
					});
					Acts.sound(mob, "entity.sheep.shear", 1.2, 0.7);
				}
			}), Look.suit("patchwork_ripper").withHead());
		local(patchling, 6);
		local(pincushion, 4);
		hunter(ripper);
		body = kit.creature(CopyBoss.body("patchwork_frame", "The Frame", EntityTypes.ZOMBIE, 2.6), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new Frame(this, level, centre, participants);
	}

	/**
	 * The Frame: the quilting frame the first quilt was stretched on, with one square left to sew and no thread that will take. It
	 * sews a running stitch of marks across the floor, pleats the floor into stripes with one left safe, pins whoever stands still,
	 * and in the second half covers one square of the floor and strikes everything that is not on it.
	 */
	private static final class Frame extends CopyBoss {
		Frame(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("tea_cake", 0.08), rare("quilters_jam", 0.05));
			basicAttack(pct(8), 1.7);
			move(runningStitch(), 1.5, 9);
			move(pleat(), 1.8, 12);
			move(circles("Pins", TEAL, 3, 14, Blk.of("cc:flannel_patch"), target -> {
				List<Vec3> spots = new ArrayList<>();
				spots.add(target.position());
				for (Vec3 each : everyone()) {
					spots.add(each.add(boss().getRandom().nextInt(7) - 3, 0, boss().getRandom().nextInt(7) - 3));
				}
				return spots;
			}), 1.5, 9);
			move(lanes("Thread Pull", THREAD, 2.0, 16, target -> {
				List<Vec3> ends = new ArrayList<>();
				for (Vec3 each : everyone()) {
					Vec3 way = com.civilcraft.slayer.Kit.flat(each.subtract(boss().position()));
					ends.add(boss().position());
					ends.add(boss().position().add(way.scale(30)));
				}
				return ends;
			}), 1.4, 8);
			move(patchOver().fromPhase(2), 2.0, 18);
			phase(0.6, () -> {
				say("&7The frame creaks. Something in it has been pulled tight.");
				call(patchling, 2, 9);
			});
			phase(0.3, () -> {
				say("&cA needle goes through the floor and comes out of the roof.");
				call(pincushion, 2, 9);
			});
		}

		/** A line of stitches walks out from it towards the target, each one marked a beat after the last. */
		private Move runningStitch() {
			return Move.of("Running Stitch", (fight, target, windup) -> {
				Vec3 from = boss().position();
				Vec3 way = com.civilcraft.slayer.Kit.flat(target.position().subtract(from)).normalize();
				for (int i = 0; i < 7; i++) {
					Vec3 at = from.add(way.scale(4 + i * 4));
					Telegraph mark = Telegraph.circle(level(), at, 1.8, windup + i * 6, THREAD);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(11), 0.4, at);
						Acts.sound(boss(), "block.wool.hit", 1.2, 1.4);
					});
				}
			});
		}

		/** The floor is pleated into three wide stripes struck one after another. One is left alone, so it is the one to be on. */
		private Move pleat() {
			return Move.of("Pleat", (fight, target, windup) -> {
				Vec3 mid = centre();
				Vec3 way = com.civilcraft.slayer.Kit.flat(target.position().subtract(mid)).normalize();
				Vec3 side = new Vec3(-way.z, 0, way.x);
				int safe = boss().getRandom().nextInt(3) - 1;
				for (int i = -1; i <= 1; i++) {
					if (i == safe) {
						continue;
					}
					Vec3 from = mid.add(side.scale(i * 10)).subtract(way.scale(24)), to = mid.add(side.scale(i * 10)).add(way.scale(24));
					Telegraph mark = Telegraph.line(level(), from, to, 8, windup + (i + 1) * 14, RUST);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(18), 0.7, mid);
						Acts.sound(boss(), "block.wool.break", 1.5, 0.6);
					});
				}
			});
		}

		/** A patch is laid over one spot of the floor. Everything that is not on the patch is struck. */
		private Move patchOver() {
			return Move.of("Patch Over", (fight, target, windup) -> {
				Vec3 spot = centre().add(boss().getRandom().nextInt(25) - 12, 0, boss().getRandom().nextInt(25) - 12);
				Telegraph mark = Telegraph.ring(level(), spot, 5, 40, windup, RUST);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(26), 0.8, spot);
					Acts.sound(boss(), "block.bell.resonate", 2, 0.6);
				});
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState oak = Blk.of("stripped_oak_log"), rail = Blk.of("spruce_planks"), red = Blk.of("red_wool"), blue = Blk.of("blue_wool"), yellow = Blk.of("yellow_wool"),
				green = Blk.of("green_wool"), white = Blk.of("white_wool"), thread = Blk.of("cc:hem_thread"), steel = Blk.of("iron_block"), gold = Blk.of("gold_block"), teal = Blk.of("cyan_wool");
			BlockState[] squares = {red, white, blue, yellow, green, teal};
			Body frame = Body.on(boss())
				.block(oak, -2.6, 3.4, 0, 0.7f, 6.8f, 0.7f).block(oak, 2.6, 3.4, 0, 0.7f, 6.8f, 0.7f)
				.block(rail, 0, 6.6, 0, 6.2f, 0.5f, 0.7f).block(rail, 0, 0.6, 0, 6.2f, 0.5f, 0.7f)
				.block(oak, -2.6, 0.2, 0, 1.2f, 0.4f, 2.8f).block(oak, 2.6, 0.2, 0, 1.2f, 0.4f, 2.8f)
				.block(steel, 0.8, 7.8, 0, 0.18f, 3.2f, 0.18f, 14f).block(gold, 0.2, 9.5, 0, 0.5f, 0.5f, 0.5f)
				.block(thread, 0.8, 5.0, 0.2, 0.08f, 1.6f, 0.08f);
			for (int i = 0; i < 2; i++) {
				for (int j = 0; j < 3; j++) {
					frame.block(squares[(i + j * 2) % squares.length], -1.3 + i * 2.0, 1.6 + j * 1.7, 0, 1.9f, 1.6f, 0.16f);
				}
			}
			frame.start();
			onCleanup(frame::stop);
		}
	}
}
