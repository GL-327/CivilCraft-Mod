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
import java.util.Iterator;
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
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy A4, Margin. Subject: one doodle, in biro, beside paragraph four, artist not named. Pencil grey ground ruled with blue lines,
 * two sheets of ruled lines overhead and a red margin line, hills hatched in graphite with giant pencils stuck in them, a fen of ink
 * and a waste that has been rubbed out. Things in the margin are drawn faintly in glass and come back as solid pencil when somebody
 * stands near them, then fade again when they leave.
 */
public final class Margin extends Copy {
	private static final String[] PARTS = {"ruled_plain", "pencil_hills", "ink_fen", "rubbed_waste"};
	private static final int INK = 0x4A78D0;
	private static final int RED = 0xD04848;
	private static final int LEAD = 0x6A6E78;
	private static final Map<Long, Long> FILLED = new HashMap<>();
	private static final Map<UUID, long[]> STILL = new HashMap<>();
	private static final Map<UUID, long[]> POINTS = new HashMap<>();
	private static final Map<UUID, long[]> MARKED = new HashMap<>();
	private static MobType scribble;
	private static MobType stickfig;
	private static MobType body;

	public Margin() {
		super(Letter.A, 4, "Margin", 0x9AB0D4);
	}

	@Override
	public String subject() {
		return "one doodle, in biro, beside paragraph four, artist not named";
	}

	@Override
	public String subjectPlace() {
		return "margin_doodle";
	}

	@Override
	public String thinPointPlace() {
		return "margin_clean_square";
	}

	@Override
	public String postPlace() {
		return "margin_desk_post";
	}

	@Override
	public String arrival() {
		return "Reading: low. The sky is ruled and somebody has drawn the hills in pencil.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:pencil_shade", "cc:ruled_page", "cc:ink_crust", "cc:eraser_crumb");
	}

	@Override
	public String bossPlace() {
		return "margin_review_floor";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Sheet(seed);
	}

	/**
	 * Once a second for each person. Anything drawn in faint glass within six blocks comes back as solid pencil and fades again when
	 * nobody is near. Three small things nobody explains: a figure reference, a pencil tapping behind you and a coffee ring under
	 * anyone who stands still too long.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		long now = level.getGameTime();
		BlockState ghost = Blk.of("light_gray_stained_glass"), solid = Blk.of("gray_concrete");
		BlockPos mid = player.blockPosition();
		for (BlockPos each : BlockPos.betweenClosed(mid.offset(-6, -4, -6), mid.offset(6, 6, 6))) {
			BlockState at = level.getBlockState(each);
			if (at.getBlock() == ghost.getBlock()) {
				BlockPos pos = each.immutable();
				level.setBlock(pos, solid, 3);
				FILLED.put(pos.asLong(), now + 160);
				if (level.getRandom().nextInt(6) == 0) {
					Sfx.burst(level, Vec3.atCenterOf(pos), ParticleTypes.ASH, 2, 0.1);
				}
			} else if (at.getBlock() == solid.getBlock() && FILLED.containsKey(each.asLong())) {
				FILLED.put(each.asLong(), now + 160);
			}
		}
		Iterator<Map.Entry<Long, Long>> it = FILLED.entrySet().iterator();
		while (it.hasNext()) {
			Map.Entry<Long, Long> entry = it.next();
			if (entry.getValue() < now) {
				BlockPos pos = BlockPos.of(entry.getKey());
				if (level.hasChunkAt(pos) && level.getBlockState(pos).getBlock() == solid.getBlock()) {
					level.setBlock(pos, ghost, 3);
				}
				it.remove();
			}
		}
		if (level.getRandom().nextInt(420) == 0) {
			Txt.actionBar(player, "&7(see fig. 2)");
		}
		if (level.getRandom().nextInt(260) == 0) {
			Vec3 back = player.getLookAngle().multiply(-3, 0, -3);
			Acts.sound(level, player.position().add(back), "block.wood.hit", 0.8, 1.7);
		}
		long[] still = STILL.computeIfAbsent(player.getUUID(), key -> new long[] {0, 0});
		if (still[0] == mid.asLong()) {
			still[1]++;
		} else {
			still[0] = mid.asLong();
			still[1] = 0;
		}
		if (still[1] >= 90 && player.onGround()) {
			still[1] = 0;
			BlockState ring = Blk.of("brown_terracotta");
			for (int i = 0; i < 28; i++) {
				double a = Math.PI * 2 * i / 28;
				BlockPos at = new BlockPos(mid.getX() + (int) Math.round(Math.cos(a) * 2.5), mid.getY() - 1, mid.getZ() + (int) Math.round(Math.sin(a) * 2.5));
				if (level.hasChunkAt(at) && !level.getBlockState(at).isAir() && level.getBlockState(at.above()).isAir()) {
					level.setBlock(at, ring, 3);
				}
			}
		}
	}

	/**
	 * Four kinds of ground in cells about 230 blocks across. The plain is a stack of sheets stepped in terraces with the ruling on every
	 * top. Hills are drawn tall and hatched, and bored through. The fen is pits of ink and scribbled ridges. The waste has been rubbed
	 * down to the desk in places.
	 */
	private static final class Sheet extends Land {
		private static final int BASE = 80;
		private static final int INKLEVEL = 66;
		private static final int SHEET = 190;
		private final BlockState ruled = b("cc:ruled_page"), shade = b("cc:pencil_shade"), crust = b("cc:ink_crust"), crumb = b("cc:eraser_crumb"), bed = b("bedrock"),
			water = b("water"), page = b("white_concrete"), grey = b("light_gray_concrete"), dark = b("gray_concrete"), blue = b("light_blue_concrete"), red = b("red_concrete"),
			desk = b("smooth_quartz"), pink = b("pink_concrete"), line = b("light_blue_stained_glass"), margin = b("red_stained_glass"), ghost = b("light_gray_stained_glass"),
			ink = b("blue_concrete"), yellow = b("yellow_concrete"), wood = b("stripped_birch_log[axis=y]"), black = b("black_concrete"), iron = b("iron_block"),
			air = b("air");

		Sheet(long seed) {
			super(seed);
		}

		@Override
		public int seaLevel() {
			return INKLEVEL + 1;
		}

		private final class Here {
			int kind;
			double blend;
			double h;
			boolean pool;
			boolean ridge;
			boolean rubbed;

			Here(int x, int z) {
				Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 230);
				kind = (int) (cell.roll(1) * 4);
				blend = Noise.step(2, 46, cell.edge());
				double base = BASE + 8 * Noise.layers(seed ^ 2, x, z, 300, 3);
				double own;
				switch (kind) {
					case 0 -> own = Math.floor((base + 14 * Noise.layers(seed ^ 3, x, z, 160, 3)) / 3) * 3;
					case 1 -> own = base + 6 + 86 * Math.pow(Noise.ridge(seed ^ 11, x, z, 140), 1.6) + 8 * Noise.layers(seed ^ 12, x, z, 40, 2);
					case 2 -> {
						own = base - 6 + 2 * Noise.layers(seed ^ 4, x, z, 40, 2);
						double p = Noise.at(seed ^ 5, x, z, 100);
						Noise.Cell dot = Noise.cell(seed ^ 6, x, z, 31);
						if (p > 0.0) {
							pool = true;
							own = INKLEVEL - 3 - p * 5;
						} else if (dot.roll(1) < 0.35 && dot.distance() < 2.5 + dot.roll(2) * 2) {
							pool = true;
							own = INKLEVEL - 4;
						} else if (Math.abs(Noise.at(seed ^ 7, x, z, 34)) < 0.045) {
							ridge = true;
							own += 4;
						}
					}
					default -> {
						own = base + 2 + 3 * Noise.layers(seed ^ 8, x, z, 50, 2);
						if (Noise.at(seed ^ 9, x, z, 70) > 0.25) {
							rubbed = true;
							own = BASE - 9;
						}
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
			return (int) (Noise.cell(seed ^ 1, x, z, 230).roll(1) * 4);
		}

		@Override
		public void column(Column c) {
			Here h = new Here(c.x, c.z);
			int top = h.top();
			c.set(c.minY, bed);
			c.fill(c.minY + 1, top, shade);
			for (int y = c.minY + 2; y < top - 3; y++) {
				if (Math.floorMod(y * 3 + (int) (c.x * 0.1 + c.z * 0.1), 11) < 2) {
					c.set(y, dark);
				}
			}
			for (int y = -52; y < top - 8; y += 4) {
				double a = Noise.at(seed ^ 81, c.x, y, c.z, 38), b = Noise.at(seed ^ 82, c.x, y, c.z, 38);
				if (Math.abs(a) < 0.06 && Math.abs(b) < 0.06 || y < 12 && Noise.at(seed ^ 84, c.x, y, c.z, 60) > 0.55) {
					c.fill(y, y + 3, air);
				}
			}
			switch (h.kind) {
				case 0 -> {
					for (int y = top - 6; y < top; y++) {
						c.set(y, Math.floorMod(y, 3) == 0 ? grey : page);
					}
					c.set(top, Math.floorMod(c.z, 8) == 0 ? blue : Math.floorMod(c.x, 96) == 0 ? red : ruled);
				}
				case 1 -> {
					for (int y = top - 40; y < top - 6; y += 1) {
						if (Noise.at(seed ^ 51, c.x, y, c.z, 26) > 0.58 && Math.floorMod(y, 2) == 0) {
							c.fill(y, y + 1, air);
						}
					}
					c.set(top, Math.floorMod(c.x + c.z, 3) == 0 || Noise.at(seed ^ 52, c.x, c.z, 60) > 0.15 && Math.floorMod(c.x - c.z, 4) == 0 ? dark : shade);
				}
				case 2 -> {
					if (h.pool) {
						c.set(top, crust);
						c.fill(top + 1, INKLEVEL, water);
					} else {
						c.set(top, h.ridge ? crust : shade);
					}
				}
				default -> {
					if (h.rubbed) {
						c.set(top, desk);
					} else {
						c.fill(top - 2, top, crumb);
						c.set(top, Noise.at(seed ^ 53, c.x, c.z, 9) > 0.35 ? pink : crumb);
					}
				}
			}
		}

		private void ring(Dresser d, double cx, int y, double cz, double r, int gap) {
			int n = (int) (r * 7);
			for (int i = 0; i < n; i++) {
				if (gap > 0 && i % gap == 0) {
					continue;
				}
				double a = Math.PI * 2 * i / n;
				d.set((int) Math.round(cx + Math.cos(a) * r), y, (int) Math.round(cz + Math.sin(a) * r), ghost);
			}
		}

		private void seg(Dresser d, int x, int y, int z, double lx, double lz, int h, double a, double b, double r1, double r2, BlockState state) {
			d.beam(x + lx * a, y + h * a, z + lz * a, x + lx * b, y + h * b, z + lz * b, r1, r2, state);
		}

		private void pencil(Dresser d, int x, int y, int z, int h, double lx, double lz) {
			seg(d, x, y, z, lx, lz, h, 0, 0.05, 0.3, 0.7, black);
			seg(d, x, y, z, lx, lz, h, 0.05, 0.16, 0.7, 2.0, wood);
			seg(d, x, y, z, lx, lz, h, 0.16, 0.9, 2.0, 2.0, yellow);
			seg(d, x, y, z, lx, lz, h, 0.9, 0.94, 2.1, 2.1, iron);
			seg(d, x, y, z, lx, lz, h, 0.94, 1.0, 2.0, 2.0, pink);
		}

		@Override
		public void dress(Dresser d) {
			// The sheets overhead: a blue line every eight blocks on two levels, and a red margin line down the first.
			for (int z = d.z0; z < d.z0 + 16; z++) {
				for (int x = d.x0; x < d.x0 + 16; x++) {
					if (Math.floorMod(z, 8) == 0) {
						d.set(x, SHEET, z, line);
					}
					if (Math.floorMod(z, 8) == 4) {
						d.set(x, SHEET + 46, z, line);
					}
					if (Math.floorMod(x, 96) == 0) {
						d.set(x, SHEET, z, margin);
					}
				}
			}
			// Hills: pencils stuck in point first and leaning, tallest where the hills are.
			d.scatter(0.1, 1, (x, y, z) -> pencil(d, x, y - 1, z, d.range(26, 56), d.range(-8.0, 8.0), d.range(-8.0, 8.0)));
			d.scatter(0.5, 1, (x, y, z) -> d.spike(x, y, z, 1.0, d.range(4, 9), d.range(-1.5, 1.5), d.range(-1.5, 1.5), dark));
			// Plain: paperclips and thumbtacks.
			d.scatter(0.08, 0, (x, y, z) -> d.arch(x, y, z, d.range(0.0, Math.PI), d.range(10.0, 16.0), d.range(6.0, 10.0), 1.0, iron));
			d.scatter(0.12, 0, (x, y, z) -> {
				d.post(x, y, z, 7, iron);
				d.disc(x, y + 7, z, 2.5, false, red);
			});
			// Fen: scribbles in the air, a loop that opens out as it goes.
			d.scatter(0.4, 2, (x, y, z) -> {
				double px = x, py = y + 2, pz = z;
				for (int i = 1; i <= 14; i++) {
					double a = i * 0.9, r = i * 0.8;
					double nx = x + Math.cos(a) * r, nz = z + Math.sin(a) * r, ny = y + 2 + i * 0.3;
					d.beam(px, py, pz, nx, ny, nz, 0.5, 0.5, ink);
					px = nx;
					py = ny;
					pz = nz;
				}
			});
			d.scatter(0.6, 2, (x, y, z) -> d.spike(x, y, z, 0.8, d.range(3, 8), d.range(-1.0, 1.0), d.range(-1.0, 1.0), crust));
			// Waste: crumbs of eraser.
			d.scatter(0.9, 3, (x, y, z) -> d.blob(x, y, z, d.range(1.0, 2.5), d.range(0.8, 1.6), d.range(1.0, 2.5), 0.4, false, pink));
			// Everywhere: things half rubbed out, drawn in faint glass.
			for (int biome = 0; biome < 4; biome++) {
				double many = biome == 3 ? 0.22 : 0.08;
				d.scatter(many, biome, (x, y, z) -> {
					d.post(x, y, z, 6, ghost);
					ring(d, x, y + 6, z, 4, 5);
					ring(d, x, y + 8, z, 2.5, 4);
					ring(d, x, y + 10, z, 1.5, 0);
				});
				d.scatter(many * 0.7, biome, (x, y, z) -> {
					int[] cx = {x, x + 7, x + 7, x};
					int[] cz = {z, z, z + 5, z + 5};
					for (int i = 0; i < 4; i++) {
						int n = (i + 1) % 4;
						d.beam(cx[i], y, cz[i], cx[i], y + 5, cz[i], 0.5, 0.5, ghost);
						d.beam(cx[i], y, cz[i], cx[n], y, cz[n], 0.5, 0.5, ghost);
						d.beam(cx[i], y + 5, cz[i], cx[n], y + 5, cz[n], 0.5, 0.5, ghost);
						d.beam(cx[i], y + 5, cz[i], x + 3.5, y + 9, z + 2.5, 0.5, 0.5, ghost);
					}
				});
				d.scatter(many * 0.5, biome, (x, y, z) -> {
					for (int i = 0; i < 4; i++) {
						ring(d, x, y + 1 + i * 3, z, 11 - i * 2.5, 4);
					}
				});
			}
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		kit.block("ruled_page", "Ruled Page", 0.9, 0, "Ground in sheets. The lines are printed and they do not stop at the edge.");
		kit.block("pencil_shade", "Pencil Shade", 1.4, 0, "Graphite laid on in diagonal strokes. It comes off on your hands.");
		kit.block("ink_crust", "Ink Crust", 1.2, 0, "Biro that dried in a heap. Pressing hard has made it very dense.");
		kit.block("eraser_crumb", "Eraser Crumb", 0.8, 0, "What is left of what was taken out. Soft and a little pink.");
		kit.ore("pencil_lead", "Pencil Lead", 0, -20, 150, 0, Items.COAL, "It is not lead. Everybody agreed to call it that a long time ago.");
		kit.ore("staple_steel", "Staple Steel", 1, -40, 130, 0, Items.IRON_NUGGET, "Thin wire bent to hold things together. Here the things have gone and it holds on anyway.");
		kit.ore("biro_ink", "Biro Ink", 2, -64, 50, 2, Items.LAPIS_LAZULI, "Blue that never ran out. It was just put down.");
		kit.ore("eraser_gum", "Eraser Gum", 3, -64, 10, 0, Items.DYE.pink(), "Rubs out whatever it touches, including some of its own edges.");
		kit.part("red_pen_nib", "Nib of the Red Pen", Items.IRON_NUGGET, "Still wet. It would like to have a word about your work.");

		kit.armour("foolscap", "Foolscap", new String[] {"Foolscap Cap", "Clipboard Plate", "Spiral Greaves", "Eraser Boots"}, 0xE6E0CC, 1.0,
				"Loose paper and a report board. It rustles and it cannot be folded flat.", DEFENSE, 40, HEALTH, 30)
			.two("Bound. +30 Defense and +40 Health.", DEFENSE, 30, HEALTH, 40)
			.four("Fair Copy: keep still for two seconds and you are written over in clean ink, with 120 more Defense and 1% of your health mended every second until you move.", STRENGTH, 40)
			.always(player -> {
				if (Acts.every(player, "foolscap_still", 2)) {
					long[] state = STILL.computeIfAbsent(player.getUUID(), key -> new long[] {0, 0});
					if (state[1] >= 2) {
						act.buff(player, "foolscap_still", 1.5, DEFENSE, 120);
						Acts.heal(player, 0.01);
					}
				}
			})
			.on(1, Kit.onHit("Strikethrough", 0, "With the whole set worn, hitting an enemy you struck in the last six seconds crosses it out with a red line and cuts it for 260 more.", (player, target) -> {
				if (Gear.setForm(player, "foolscap") <= 0) {
					return;
				}
				long now = Tasks.tick();
				long[] seen = MARKED.get(target.getUUID());
				MARKED.put(target.getUUID(), new long[] {now});
				if (MARKED.size() > 300) {
					MARKED.values().removeIf(each -> each[0] < now - 120);
				}
				if (seen != null && now - seen[0] < 120) {
					act.strike(player, target, 260);
					Beam.fire(player.level(), target.getEyePosition().add(-1.2, 0.3, 0), target.getEyePosition().add(1.2, -0.3, 0), new Beam.Options(RED, 0.1f, 8, false));
					Acts.sound(player, "item.book.page_turn", 1, 0.8);
				}
			})).winged().make();

		kit.gear("steel_rule", "Steel Rule", ItemKind.SWORD, true, "An engineer's rule. Held by the zero end it is a sword and held by the other it is a ruler.",
			List.of(Kit.click("Rule a Line", 60, 9, "Draws a straight line 18 blocks ahead. Everything on it is cut for 260 and held almost still for two seconds.", player -> {
				ServerLevel level = player.level();
				Vec3 eye = player.getEyePosition().add(0, -0.4, 0), look = player.getLookAngle(), end = eye.add(look.scale(18));
				Gear.along(player, eye, end, 1.1).forEach(each -> {
					act.strike(player, each, 260);
					Acts.effect(each, MobEffects.SLOWNESS, 2, 6);
				});
				Beam.fire(level, eye, end, new Beam.Options(INK, 0.12f, 12, true));
				Acts.sound(player, "item.book.page_turn", 1, 1.4);
			})), DAMAGE, 205, STRENGTH, 85, CRIT_DAMAGE, 50, INTELLIGENCE, 30);
		kit.gear("sharpened_pencil", "Sharpened Pencil", ItemKind.SPEAR, false, "A whole pencil, sharpened until it was a spear. It still has the rubber on the other end.",
			List.of(Kit.onHit("Point", 0, "Every third hit on the same enemy inside five seconds drives the lead in and cuts it for 420.", (player, target) -> {
				long now = Tasks.tick();
				if (POINTS.size() > 300) {
					POINTS.values().removeIf(each -> each[1] < now - 100);
				}
				long[] count = POINTS.computeIfAbsent(target.getUUID(), key -> new long[] {0, now});
				if (now - count[1] > 100) {
					count[0] = 0;
				}
				count[1] = now;
				count[0]++;
				if (count[0] >= 3) {
					count[0] = 0;
					act.strike(player, target, 420);
					Sfx.burst(player.level(), target.getEyePosition(), ParticleTypes.ASH, 12, 0.2);
					Acts.sound(player, "entity.player.attack.crit", 1, 0.7);
				}
			})), DAMAGE, 180, STRENGTH, 85, SPEED, 10);
		kit.gear("rubber_band_bow", "Rubber Band Bow", ItemKind.BOW, false, "Strung with a rubber band. It was a stretch.",
			List.of(Kit.onHit("Snap Back", 0, "An arrow that lands pulls the enemy toward you and cuts it for 150.", (player, target) -> {
				act.strike(player, target, 150);
				if (!Gear.resistsControl(target)) {
					Vec3 pull = player.position().subtract(target.position()).multiply(1, 0, 1).normalize().scale(1.1);
					target.setDeltaMovement(pull.x, 0.3, pull.z);
					target.needsSync = true;
				}
				Acts.sound(player, "entity.fishing_bobber.retrieve", 1, 1.5);
			})), DAMAGE, 170, STRENGTH, 75, CRIT_CHANCE, 12);
		kit.gear("three_hole_punch", "Three Hole Punch", ItemKind.MACE, false, "It makes three holes in whatever is put in it. Usually paper.",
			List.of(Kit.click("Three Holes", 55, 8, "Marks three circles in a line ahead, three blocks apart. Each lands in turn and cuts everything in it for 230 and throws it up.", player -> {
				ServerLevel level = player.level();
				Vec3 way = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				for (int i = 1; i <= 3; i++) {
					Vec3 at = player.position().add(way.scale(3.5 * i));
					Telegraph.circle(level, at, 2.5, 8 + i * 8, RED).onFire(() -> {
						Gear.nearby(level, at, 2.5, Gear.enemies(player)).forEach(each -> {
							act.strike(player, each, 230);
							if (!Gear.resistsControl(each)) {
								each.setDeltaMovement(0, 0.8, 0);
								each.needsSync = true;
							}
						});
						Acts.sound(level, at, "block.piston.contract", 1.2, 1.4);
					});
				}
			})), DAMAGE, 235, STRENGTH, 100, DEFENSE, 25);
		kit.gear("stapler", "Stapler", ItemKind.STAFF, false, "It has never been used on paper. The staples are somebody's idea of a joke.",
			List.of(Kit.click("Staple", 70, 12, "Fires a staple 24 blocks at the first enemy in line. It takes 300 and cannot move for three seconds.", player -> {
				Vec3 eye = player.getEyePosition().add(0, -0.3, 0), end = eye.add(player.getLookAngle().scale(24));
				List<LivingEntity> hit = Gear.along(player, eye, end, 0.9);
				if (hit.isEmpty()) {
					return;
				}
				LivingEntity first = hit.stream().min((a, b) -> Double.compare(a.distanceToSqr(player), b.distanceToSqr(player))).get();
				act.strike(player, first, 300);
				Acts.effect(first, MobEffects.SLOWNESS, 3, 8);
				Beam.fire(player.level(), eye, first.getBoundingBox().getCenter(), new Beam.Options(0xC4CCD8, 0.1f, 6, true));
				Acts.sound(player, "block.chain.hit", 1.2, 1.6);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "drafting_pick", "Drafting Pick", "A mechanical pencil with a great deal more to say.",
			Kit.click("Trace", 30, 20, "Traces the rock. The five nearest ores of this world within 14 blocks are circled for five seconds.", player -> {
				ServerLevel level = player.level();
				Set<net.minecraft.world.level.block.Block> ores = new HashSet<>();
				ores().forEach(ore -> ores.add(Blk.of("cc:" + ore.blockId()).getBlock()));
				BlockPos mid = player.blockPosition();
				List<BlockPos> found = new ArrayList<>();
				for (BlockPos each : BlockPos.betweenClosed(mid.offset(-14, -14, -14), mid.offset(14, 14, 14))) {
					if (ores.contains(level.getBlockState(each).getBlock())) {
						found.add(each.immutable());
					}
				}
				found.sort((a, b) -> Double.compare(a.distSqr(mid), b.distSqr(mid)));
				for (int i = 0; i < Math.min(5, found.size()); i++) {
					Vec3 centre = Vec3.atCenterOf(found.get(i));
					for (int k = 0; k < 5; k++) {
						Tasks.later(k * 20, () -> Sfx.circle(level, centre, 0.9, ParticleTypes.END_ROD, 14));
					}
				}
				Acts.sound(player, "item.book.page_turn", 1, 0.9);
			}));
		kit.tool(ItemKind.TOOL_AXE, "paper_cutter", "Paper Cutter", "One long blade on a hinge. Keep your fingers on the other side.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "dustpan", "Dustpan", "For the crumbs. There are always crumbs.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "spiral_rake", "Spiral Rake", "The rows come out bound at the edge.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "bobbin_rod", "Bobbin Rod", "Cotton on a reel. What bites comes up with a tag on it.", null, INTELLIGENCE, 20);

		kit.charm("paperclip", "Paperclip", Items.IRON_NUGGET, "Holds things together. Nobody asked what.",
			"While you have not moved for two seconds you have 90 more Defense.", player -> {
				long[] state = STILL.get(player.getUUID());
				if (state != null && state[1] >= 2) {
					act.buff(player, "paperclip", 1.5, DEFENSE, 90);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("eraser_stub", "Eraser Stub", Items.DYE.pink(), "Worn down to the sleeve. It has taken out a great deal.",
			"Fire is rubbed out as it starts, and below half health you have 60 more Defense.", player -> {
				player.clearFire();
				if (Vitals.hp(player) < Vitals.maxHp(player) * 0.5) {
					act.buff(player, "eraser_stub", 1.5, DEFENSE, 60);
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("meeting_biscuit", "Meeting Biscuit", Items.COOKIE, "From the plate in the middle. Nobody saw who brought it.", "Eat", "Heals 25% of your health and gives 60 more Defense for 20 seconds.", 25, player -> {
			Acts.heal(player, 0.25);
			act.buff(player, "meeting_biscuit", 20, DEFENSE, 60);
		}, "minecraft:wheat", 2, "minecraft:sugar", 1);
		kit.food("desk_tea", "Desk Tea", Items.HONEY_BOTTLE, "Left by somebody who went to get a pen. It has been a while.", "Drink",
			"Gives 50 more Intelligence and 20 more Speed for 40 seconds and puts you out if you are on fire.", 40, player -> {
				act.buff(player, "desk_tea", 40, INTELLIGENCE, 50, SPEED, 20);
				player.clearFire();
			}, "minecraft:glass_bottle", 1, "minecraft:sugar", 1);
		kit.odd("biro_stub", "Biro Stub", Items.INK_SAC, "The pen that drew the doodle. It was pressed very hard.",
			Kit.click("Scribble", 0, 30, "Scribbles over a circle five blocks wide, ten blocks ahead. For three seconds everything in it is cut for 70 every half second.", player -> {
				ServerLevel level = player.level();
				Vec3 at = player.position().add(com.civilcraft.slayer.Kit.flat(player.getLookAngle()).scale(10));
				Tasks.Handle scrawl = Tasks.every(10, () -> {
					Gear.nearby(level, at, 5, Gear.enemies(player)).forEach(each -> act.strike(player, each, 70));
					Sfx.circle(level, at.add(0, 0.3, 0), 5, ParticleTypes.SQUID_INK, 30);
					Sfx.circle(level, at.add(0, 0.5, 0), 2.5, ParticleTypes.SQUID_INK, 14);
				});
				Tasks.later(60, scrawl::cancel);
				Acts.sound(player, "item.brush.brushing.sand", 1.2, 1.2);
			}));

		creatures(kit);
		site("margin_footnote", "The Footnote", 4, "margin_scribble", "margin_scribble", "margin_stickfig");
		site("margin_mug", "The Mug", 3, "margin_scribble", "margin_stickfig", "margin_scribble");
		site("margin_cradle", "The Cradle", 3, "margin_stickfig", "margin_scribble", "margin_stickfig");
		site("margin_paperclip", "The Paperclip", 3, "margin_stickfig", "margin_scribble");
		kit.loot("margin_footnote", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("meeting_biscuit", 1, 3, 0.6), Loot.rare("paperclip", 0.02));
		kit.loot("margin_mug", Loot.drop("desk_tea", 1, 3, 0.8), Loot.drop("meeting_biscuit", 1, 3, 0.7), Loot.drop("minecraft:sugar", 2, 8, 0.6), Loot.rare("paperclip", 0.02));
		kit.loot("margin_cradle", Loot.drop("minecraft:iron_ingot", 2, 7, 0.7), Loot.drop("desk_tea", 1, 2, 0.5), Loot.drop("meeting_biscuit", 1, 2, 0.5), Loot.rare("eraser_stub", 0.02));
		kit.loot("margin_paperclip", Loot.drop("minecraft:paper", 4, 12, 0.8), Loot.drop("desk_tea", 1, 2, 0.5), Loot.rare("eraser_stub", 0.02));
		kit.loot("margin_review_floor", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("desk_tea", 2, 4, 0.8));
		kit.loot("margin_doodle", Loot.drop("biro_stub", 1, 1, 1.0), Loot.drop("minecraft:paper", 3, 8, 0.7));
		kit.loot("margin_clean_square", Loot.drop("minecraft:paper", 1, 3, 0.4), Loot.drop("desk_tea", 1, 1, 0.5));
		kit.loot("margin_desk_post", Loot.drop("meeting_biscuit", 2, 4, 0.8), Loot.drop("desk_tea", 1, 3, 0.8), Loot.drop("minecraft:paper", 4, 10, 0.7));
	}

	private void creatures(Kit kit) {
		scribble = kit.creature(MobType.define("margin_scribble", EntityTypes.ZOMBIE).name("Scribble").hp(30).speed(1.0).every(30, mob -> {
			// It goes round you instead of at you. Round and round.
			if (mob.getTarget() instanceof ServerPlayer player && mob.distanceToSqr(player) < 100) {
				Vec3 off = player.position().subtract(mob.position());
				Vec3 side = new Vec3(-off.z, 0, off.x).normalize();
				mob.setDeltaMovement(side.scale(0.5).add(0, 0.2, 0));
				mob.needsSync = true;
			}
		}), Look.suit("margin_scribble").withHead());
		stickfig = kit.creature(MobType.define("margin_stickfig", EntityTypes.STRAY).name("Stick Figure").hp(22).every(40, mob -> {
			// It waves. Wave back and it forgets what it came for.
			if (mob.getTarget() instanceof ServerPlayer player && player.isShiftKeyDown()) {
				mob.setTarget(null);
				Sfx.burst((ServerLevel) mob.level(), mob.getEyePosition(), ParticleTypes.HAPPY_VILLAGER, 3, 0.3);
			}
		}), Look.suit("margin_stickfig").withHead());
		MobType circler = kit.creature(MobType.define("margin_circler", EntityTypes.VINDICATOR).name("Circler").hp(40).speed(1.1).scale(1.1).every(50, mob -> {
			// It draws a ring round where you are standing. It tells you first and then it checks whether you are still there.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 16 && player.distanceToSqr(mob) < 900) {
				Vec3 at = player.position();
				ServerLevel level = (ServerLevel) mob.level();
				Telegraph.circle(level, at, 3, 30, RED).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) < 3) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.1).knockback(0));
					}
				});
				Acts.sound(mob, "item.brush.brushing.gravel", 1.2, 0.8);
			}
		}), Look.suit("margin_circler").withHead());
		local(scribble, 6);
		local(stickfig, 4);
		hunter(circler);
		body = kit.creature(CopyBoss.body("margin_red_pen", "The Red Pen", EntityTypes.ZOMBIE, 2.8), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new RedPen(this, level, centre, participants);
	}

	/**
	 * The Red Pen: it went through the page marking what it did not like and has not been told it is finished. It crosses the floor out
	 * in two strokes, marks a grid with an X and then a plus, points at everyone with a bang, circles errors, runs down the margin and
	 * in the second half turns the page like a fan.
	 */
	private static final class RedPen extends CopyBoss {
		RedPen(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("three_hole_punch", 0.06), rare("stapler", 0.06));
			basicAttack(pct(9), 1.7);
			move(strikeThrough(), 1.6, 11);
			move(crossOut(), 1.8, 14);
			move(seeMe(), 1.7, 12);
			move(circles("Circle It", RED, 3.5, 17, null, target -> List.of(target.position())), 1.4, 8);
			move(lanes("Margin Run", RED, 2.4, 18, target -> {
				List<Vec3> ends = new ArrayList<>();
				int safe = boss().getRandom().nextInt(4);
				for (int i = 0; i < 4; i++) {
					if (i == safe) {
						continue;
					}
					Vec3 mid = centre().add(-18 + i * 12, 0, 0);
					ends.add(mid.add(0, 0, -27));
					ends.add(mid.add(0, 0, 27));
				}
				return ends;
			}), 1.5, 9);
			move(pageTurn().fromPhase(2), 1.8, 14);
			phase(0.6, () -> {
				say("&7It writes something beside you. It is only a question mark.");
				call(stickfig, 2, 9);
			});
			phase(0.3, () -> {
				say("&cThe red gets brighter. It has found a lot more to say.");
				call(scribble, 3, 9);
			});
		}

		/** Two strokes across the whole floor, the second at right angles, so the place to stand is a corner. */
		private Move strikeThrough() {
			return Move.of("Strike Through", (fight, target, windup) -> {
				double a = boss().getRandom().nextDouble() * Math.PI;
				Vec3 mid = centre();
				for (int pass = 0; pass < 2; pass++) {
					Vec3 dir = new Vec3(Math.cos(a + pass * Math.PI / 2), 0, Math.sin(a + pass * Math.PI / 2));
					Telegraph mark = Telegraph.line(level(), mid.subtract(dir.scale(26)), mid.add(dir.scale(26)), 3.0, windup + pass * 24, RED);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(19), 0.8, mid);
						Acts.sound(boss(), "item.brush.brushing.gravel", 2, 0.6);
					});
				}
			});
		}

		/** A grid of cells struck in an X first and in a plus a moment after. */
		private Move crossOut() {
			return Move.of("Cross Out", (fight, target, windup) -> {
				Vec3 mid = centre();
				for (int pass = 0; pass < 2; pass++) {
					for (int i = -2; i <= 2; i++) {
						for (int j = -2; j <= 2; j++) {
							boolean cross = pass == 0 ? Math.abs(i) == Math.abs(j) : i == 0 || j == 0;
							if (!cross) {
								continue;
							}
							Vec3 at = mid.add(i * 9.5, 0, j * 9.5);
							if (at.distanceTo(mid) > 25) {
								continue;
							}
							Telegraph mark = Telegraph.circle(level(), at, 4.2, windup + pass * 30, pass == 0 ? RED : INK);
							fight.mark(mark, () -> fight.hit(mark, pct(15), 0.5, at));
						}
					}
				}
			});
		}

		/** An exclamation mark at everyone: a long stroke from the pen to just short of them and a dot where they stand. */
		private Move seeMe() {
			return Move.of("See Me", (fight, target, windup) -> {
				Vec3 from = boss().position();
				for (Vec3 each : everyone()) {
					Vec3 way = com.civilcraft.slayer.Kit.flat(each.subtract(from));
					Vec3 stop = each.subtract(way.scale(6));
					Telegraph stroke = Telegraph.line(level(), from, stop, 2.2, windup, RED);
					fight.mark(stroke, () -> fight.hit(stroke, pct(18), 0.6, from));
					Telegraph dot = Telegraph.circle(level(), each, 2.6, windup + 6, RED);
					fight.mark(dot, () -> fight.hit(dot, pct(24), 0.8, each));
				}
			});
		}

		/** Second half. Three spokes sweep round the floor one after another, a page turned over. */
		private Move pageTurn() {
			return Move.of("Page Turn", (fight, target, windup) -> {
				Vec3 mid = centre();
				double a = boss().getRandom().nextDouble() * Math.PI * 2;
				for (int i = 0; i < 3; i++) {
					double ang = a + i * 0.7;
					Vec3 end = mid.add(Math.cos(ang) * 28, 0, Math.sin(ang) * 28);
					Telegraph mark = Telegraph.line(level(), mid, end, 4.0, windup + i * 18, RED);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(22), 0.7, mid);
						Acts.sound(boss(), "item.book.page_turn", 2, 0.6);
					});
				}
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState redb = Blk.of("red_concrete"), white = Blk.of("white_concrete"), black = Blk.of("black_concrete"), iron = Blk.of("iron_block"),
				glass = Blk.of("light_blue_stained_glass"), core = Blk.of("sea_lantern");
			Body pen = Body.on(boss())
				.block(redb, 0, 0.15, 0, 4.0f, 0.2f, 4.0f, 45f)
				.block(black, 0, 0.6, 0, 0.7f, 1.2f, 0.7f).block(iron, 0, 1.5, 0, 1.2f, 0.8f, 1.2f).block(iron, 0, 2.2, 0, 1.8f, 0.8f, 1.8f)
				.block(black, 0, 3.4, 0, 2.2f, 1.6f, 2.2f)
				.block(redb, 0, 7.0, 0, 2.5f, 5.6f, 2.5f)
				.block(white, 0, 5.2, 0, 2.7f, 0.3f, 2.7f).block(white, 0, 8.6, 0, 2.7f, 0.3f, 2.7f)
				.block(glass, 0, 6.8, 1.27, 0.9f, 3.0f, 0.1f).block(core, 0, 6.8, 1.2, 0.5f, 2.6f, 0.08f)
				.block(white, 0, 10.2, 0, 2.9f, 2.4f, 2.9f).block(iron, 0, 10.5, 1.55, 0.5f, 2.6f, 0.3f)
				.block(black, -0.5, 7.9, 1.27, 0.3f, 0.3f, 0.1f).block(black, 0.5, 7.9, 1.27, 0.3f, 0.3f, 0.1f);
			pen.start();
			onCleanup(pen::stop);
		}
	}
}
