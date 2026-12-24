package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.data.JsonStore;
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
import java.util.WeakHashMap;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy E6, Inside the Bone. Subject: the inside of one bone at the joint in D-6. The spongy middle of a bone at the size of a country:
 * struts and arches of pale lattice that run for miles, terraces of hard outer shell, lakes of red marrow in the hollows and fields of
 * knit bone where an old break set. The ground has a pulse. The one thing only this copy does is to mend: every block a person digs
 * out of the lattice is laid again a day later as new bone, and the new bone has ore in it. A mine here is a field.
 */
public final class InsideTheBone extends Copy {
	private static final String[] PARTS = {"strut_country", "marrow_lakes", "cortex_shelves", "knit_fields"};
	private static final int BONE = 0xE8DCC8;
	private static final int MARROW = 0xB02030;
	private static final int KNIT = 0xF4EAD6;
	/** A day by the game's own clock: the time a dug block takes to be laid again. */
	private static final long DAY = 24000L;

	/** Every block dug out of this copy that has not been laid again: its position and the game time it was dug at. Kept between visits. */
	public static final class Mends {
		public List<long[]> held = new ArrayList<>();
	}

	private static final JsonStore<Mends> MENDS = JsonStore.open("insidebone_mends.json", Mends.class, Mends::new);
	private static final Map<UUID, long[]> PULSE = new HashMap<>();
	private static final Map<UUID, double[]> SCARS = new HashMap<>();
	private static final Map<UUID, double[]> STILL = new HashMap<>();
	private static final Map<UUID, long[]> CALLUS = new HashMap<>();
	private static final Map<UUID, long[]> SAWS = new HashMap<>();
	private static final Map<LivingEntity, Vec3> WATCHED = new WeakHashMap<>();
	private static final Set<Block> MENDABLE = new HashSet<>();
	private static final List<BlockState> ORE_STATES = new ArrayList<>();
	private static boolean armed;
	private static Block tally;
	private static Acts acts;
	private static MobType marrowling;
	private static MobType splinter;
	private static MobType body;

	public InsideTheBone() {
		super(Letter.E, 6, "Inside the Bone", 0xE0CFB4);
	}

	@Override
	public String subject() {
		return "the inside of one bone at the joint in D-6, marrow present";
	}

	@Override
	public String subjectPlace() {
		return "insidebone_the_cut_bone";
	}

	@Override
	public String thinPointPlace() {
		return "insidebone_seed_hollow";
	}

	@Override
	public String postPlace() {
		return "insidebone_post";
	}

	@Override
	public String arrival() {
		return "Reading: warm. The ground is keeping a beat and it is not yours.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:insidebone_lattice", "cc:insidebone_cortex", "cc:insidebone_callus");
	}

	@Override
	public String bossPlace() {
		return "insidebone_callus_floor";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Bone(seed);
	}

	/**
	 * Once a second. The ground beats under everyone: once a second while they walk, twice as fast the moment they run, and it does not
	 * slow down when they stop. Now and then a crack runs across the sky and a day later it has set. Every few seconds the bone that was
	 * dug out of the lattice a day ago is laid again where somebody is near enough to see it.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		long now = level.getGameTime();
		long[] beat = PULSE.computeIfAbsent(player.getUUID(), key -> new long[1]);
		boolean fast = now < beat[0];
		if (player.isSprinting()) {
			beat[0] = now + 20L * (35 + level.getRandom().nextInt(40));
			fast = true;
		}
		Vec3 under = player.position().add(0, -1.5, 0);
		Acts.sound(level, under, "entity.warden.heartbeat", 0.6, fast ? 1.5 : 0.7);
		if (fast) {
			Tasks.later(10, () -> Acts.sound(level, under, "entity.warden.heartbeat", 0.5, 1.5));
		}
		if (Acts.every(player, "insidebone_mend", 4)) {
			mend(level, player);
		}
		double[] scar = SCARS.get(player.getUUID());
		if (scar != null && now / DAY > (long) scar[6]) {
			SCARS.remove(player.getUUID());
			if (player.position().distanceToSqr(scar[0], scar[1], scar[2]) < 160 * 160) {
				Vec3 a = new Vec3(scar[0], scar[1], scar[2]), b = new Vec3(scar[3], scar[4], scar[5]);
				for (int i = 0; i < 6; i++) {
					Tasks.later(i * 10, () -> Sfx.line(level, a, b, ParticleTypes.WHITE_ASH, 1.0));
				}
				Acts.sound(level, a.add(b).scale(0.5), "block.bone_block.hit", 2.0, 0.6);
			}
		} else if (scar == null && level.getRandom().nextInt(1800) == 0) {
			double turn = level.getRandom().nextDouble() * Math.PI;
			Vec3 dir = new Vec3(Math.cos(turn), 0, Math.sin(turn)), mid = player.position().add(dir.z * 30, 60, -dir.x * 30);
			Vec3 a = mid.subtract(dir.scale(35)), b = mid.add(dir.scale(35));
			Sfx.line(level, a, b, ParticleTypes.CRIT, 1.2);
			for (int i = 0; i < 3; i++) {
				Tasks.later(i * 6, () -> Acts.sound(level, mid, "block.bone_block.break", 3.0, 0.5));
			}
			SCARS.put(player.getUUID(), new double[] {a.x, a.y, a.z, b.x, b.y, b.z, now / DAY});
		}
	}

	/** Lays again every block dug out a day ago within reach of the person, unless somebody is standing in its place. */
	private static void mend(ServerLevel level, ServerPlayer player) {
		long now = level.getGameTime();
		BlockPos here = player.blockPosition();
		int[] laid = {0};
		boolean changed = MENDS.get().held.removeIf(record -> {
			if (laid[0] >= 80 || now - record[1] < DAY) {
				return false;
			}
			BlockPos at = BlockPos.of(record[0]);
			if (Math.abs(at.getX() - here.getX()) > 96 || Math.abs(at.getZ() - here.getZ()) > 96 || !level.hasChunkAt(at)) {
				return false;
			}
			if (level.getNearestPlayer(at.getX() + 0.5, at.getY() + 0.5, at.getZ() + 0.5, 2.6, false) != null) {
				return false;
			}
			BlockState now0 = level.getBlockState(at);
			if (!now0.isAir() && now0.getFluidState().isEmpty()) {
				return true;
			}
			laid[0]++;
			double roll = Noise.unit(Noise.hash(record[0], record[1], 77));
			BlockState state = Blk.of("cc:insidebone_callus");
			if (!ORE_STATES.isEmpty() && roll < 0.28) {
				double pick = roll / 0.28;
				state = ORE_STATES.get(pick < 0.5 ? 0 : pick < 0.8 ? 1 : pick < 0.95 ? 2 : 3);
			}
			level.setBlock(at, state, 3);
			if (laid[0] % 6 == 1) {
				Sfx.burst(level, Vec3.atCenterOf(at), ParticleTypes.WHITE_ASH, 6, 0.05);
				Acts.sound(level, Vec3.atCenterOf(at), "block.bone_block.hit", 0.7, 0.8);
			}
			return true;
		});
		if (changed) {
			MENDS.markDirty();
		}
	}

	/** What the post's tally says: how many dug places have been laid again nearby and how many are still waiting. */
	private static void tally(ServerPlayer player, BlockPos post, long now) {
		int ready = 0, waiting = 0;
		long nearest = Long.MAX_VALUE;
		BlockPos where = null;
		for (long[] record : MENDS.get().held) {
			BlockPos at = BlockPos.of(record[0]);
			long reach = (long) (at.getX() - post.getX()) * (at.getX() - post.getX()) + (long) (at.getZ() - post.getZ()) * (at.getZ() - post.getZ());
			if (reach > 300L * 300L) {
				continue;
			}
			if (now - record[1] >= DAY) {
				ready++;
				if (reach < nearest) {
					nearest = reach;
					where = at;
				}
			} else {
				waiting++;
			}
		}
		String line = "&7The tally has " + waiting + " dug places still setting.";
		if (ready > 0 && where != null) {
			int dx = where.getX() - post.getX(), dz = where.getZ() - post.getZ();
			String way = Math.abs(dx) > Math.abs(dz) ? (dx > 0 ? "east" : "west") : (dz > 0 ? "south" : "north");
			line += " " + ready + " are mended and waiting for you. The nearest is " + (int) Math.sqrt(nearest) + " blocks " + way + ".";
		} else {
			line += " None are mended yet.";
		}
		Txt.actionBar(player, line);
		Acts.sound(player, "block.bone_block.hit", 0.8, 1.2);
	}

	/**
	 * Four kinds of ground in cells about 240 blocks across. Strut country is a network of ridges with the middle of each one eaten into
	 * pockets. Marrow lakes are red basins with posts and islands standing in them. Cortex shelves climb in terraces of hard white shell with
	 * pockets cut under every lip. Knit fields are rolling ground of new bone over an old break. Below the surface every kind is porous.
	 */
	private static final class Bone extends Land {
		private static final int BASE = 66;
		private static final int WATER = 63;
		private final BlockState lattice = b("cc:insidebone_lattice"), cortex = b("cc:insidebone_cortex"), marrow = b("cc:insidebone_marrow"), callus = b("cc:insidebone_callus"),
			bed = b("bedrock"), water = b("water"), air = b("air"), pale = b("bone_block[axis=y]");

		Bone(long seed) {
			super(seed);
		}

		@Override
		public int seaLevel() {
			return WATER + 1;
		}

		private double height(int kind, int x, int z) {
			if (kind == 0) {
				double ridge = 0.6 * Noise.ridge(seed ^ 11, x, z, 44) + 0.4 * Noise.ridge(seed ^ 12, x, z, 90);
				return BASE + 6 + 70 * Math.pow(ridge, 1.8) + 5 * Noise.at(seed ^ 13, x, z, 12);
			}
			if (kind == 1) {
				double floor = BASE - 24 + 14 * (0.5 + 0.5 * Noise.layers(seed ^ 21, x, z, 70, 3));
				double isle = Noise.at(seed ^ 22, x, z, 40);
				return isle > 0.55 ? Math.max(floor, BASE - 22 + (isle - 0.55) / 0.45 * 38) : floor;
			}
			if (kind == 2) {
				double t = 0.5 + 0.5 * Noise.layers(seed ^ 31, x, z, 120, 3);
				return BASE + 8 + 8 * Math.floor(Math.clamp(t, 0, 0.999) * 9) + 1.5 * Noise.at(seed ^ 32, x, z, 9);
			}
			return BASE + 8 + 22 * Math.pow(0.5 + 0.5 * Noise.layers(seed ^ 41, x, z, 60, 3), 1.4) + 3 * Noise.at(seed ^ 43, x, z, 10);
		}

		private int kind(int x, int z) {
			return (int) (Noise.cell(seed ^ 1, x, z, 240).roll(1) * 4);
		}

		private int top(int x, int z) {
			Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 240);
			int kind = (int) (cell.roll(1) * 4);
			return (int) Math.round(Noise.mix(BASE, height(kind, x, z), Noise.step(2, 50, cell.edge())));
		}

		@Override
		public int surface(int x, int z) {
			return top(x, z);
		}

		@Override
		public int biome(int x, int z) {
			return kind(x, z);
		}

		@Override
		public void column(Column c) {
			int kind = kind(c.x, c.z), top = top(c.x, c.z);
			c.set(c.minY, bed);
			c.fill(c.minY + 1, Math.min(top, -24), cortex);
			c.fill(Math.max(c.minY + 1, -23), top, lattice);
			// The porous middle: cells of air four blocks tall wherever a slow field is high, more of them the further down.
			double open = kind == 2 ? 0.22 : 0.30;
			for (int y = c.minY + 6; y < top - 5; y += 4) {
				if (Noise.at(seed ^ 61, c.x, y, c.z, 22) > open + (y < 0 ? 0.0 : 0.04)) {
					c.fill(y, y + 3, air);
				}
			}
			if (kind == 2) {
				// A pocket cut under every lip of a terrace so the shelves overhang.
				for (int y = top - 15; y < top - 5; y += 2) {
					if (Noise.at(seed ^ 62, c.x, y, c.z, 11) > 0.05) {
						c.fill(y, y + 1, air);
					}
				}
			}
			switch (kind) {
				case 0 -> {
					c.fill(top - 2, top - 1, lattice);
					c.set(top, Noise.at(seed ^ 63, c.x, c.z, 20) > 0.5 ? callus : lattice);
				}
				case 1 -> {
					c.fill(top - 3, top, marrow);
					if (top < WATER) {
						c.fill(top + 1, WATER, water);
					} else if (top < WATER + 3) {
						c.set(top, marrow);
					}
				}
				case 2 -> {
					c.fill(top - 3, top, cortex);
					c.set(top, Noise.at(seed ^ 64, c.x, c.z, 7) > 0.4 ? pale : cortex);
				}
				default -> {
					c.fill(top - 3, top, callus);
					c.set(top, callus);
				}
			}
		}

		@Override
		public void dress(Dresser d) {
			// Strut country: arches of lattice, shell pillars and the odd lump of marrow.
			d.scatter(0.35, 0, (x, y, z) -> d.arch(x, y, z, d.range(0.0, Math.PI), d.range(16.0, 28.0), d.range(10.0, 22.0), d.range(1.6, 2.6), lattice));
			d.scatter(0.3, 0, (x, y, z) -> d.spike(x, y, z, d.range(2.0, 3.4), d.range(14, 34), d.range(-3.0, 3.0), d.range(-3.0, 3.0), cortex));
			d.scatter(0.2, 0, (x, y, z) -> d.blob(x, y, z, d.range(2.0, 3.5), d.range(1.5, 2.5), d.range(2.0, 3.5), 0.4, false, marrow));
			// Marrow lakes: posts standing in the red and bone beads drifted on the shore.
			d.scatter(0.5, 1, (x, y, z) -> d.post(x, y - 1, z, d.range(5, 14), cortex));
			d.scatter(0.3, 1, (x, y, z) -> d.blob(x, y, z, d.range(2.5, 4.0), 1.5, d.range(2.5, 4.0), 0.3, false, callus));
			// Cortex shelves: great ribs of shell leaning over the terraces and stacks of pale bone.
			d.scatter(0.3, 2, (x, y, z) -> d.arch(x, y, z, d.range(0.0, Math.PI), d.range(20.0, 28.0), d.range(18.0, 30.0), d.range(2.4, 3.4), pale));
			d.scatter(0.4, 2, (x, y, z) -> d.spike(x, y, z, d.range(1.5, 2.6), d.range(8, 20), d.range(-2.0, 2.0), d.range(-2.0, 2.0), pale));
			// Knit fields: scars of ridged bone and lumps where it set twice.
			d.scatter(0.6, 3, (x, y, z) -> {
				double a = d.range(0.0, Math.PI), len = d.range(8.0, 15.0);
				d.beam(x, y, z, x + Math.cos(a) * len, y + 1, z + Math.sin(a) * len, 1.3, 0.8, pale);
			});
			d.scatter(0.5, 3, (x, y, z) -> d.blob(x, y, z, d.range(3.0, 6.0), d.range(2.0, 3.5), d.range(3.0, 6.0), 0.35, false, cortex));
			d.scatter(0.12, 3, (x, y, z) -> d.arch(x, y, z, d.range(0.0, Math.PI), d.range(14.0, 22.0), d.range(8.0, 14.0), 2.0, callus));
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("insidebone_lattice", "Spongy Bone", 1.6, 0, "Light for its size and full of rooms. Everything here is built out of rooms.");
		kit.block("insidebone_cortex", "Cortex", 3.0, 0, "The hard white shell of a bone. It is smooth on the outside and it has never been touched.");
		kit.block("insidebone_marrow", "Packed Marrow", 0.6, 6, "Red and slightly warm. It gives a little when you press it and then it gives a little back.");
		kit.block("insidebone_callus", "Callus", 1.2, 0, "New bone laid down over a break. It is neater than the old and it is not as good.");
		kit.block("insidebone_tally", "Tally Post", 1.0, 7, "A post notched once for every place that was dug and was later laid again.");
		kit.ore("insidebone_trabecite", "Trabecite", 0, -20, 140, 0, Items.BONE_MEAL, "Mineral laid along the lines of stress. It is where the weight would have gone.");
		kit.ore("insidebone_haemgold", "Haemgold", 1, -50, 110, 2, Items.GOLD_NUGGET, "Gold in the red. It comes out of the marrow still warm and goes cold on the way to the post.");
		kit.ore("insidebone_splintstone", "Splintstone", 2, -64, 60, 0, Items.FLINT, "Chips of the old break. They are sharp and they all fit back together.");
		kit.ore("insidebone_knitglass", "Knitglass", 3, -64, 20, 4, Items.PRISMARINE_SHARD, "Clear bone from where a break set cleanly. It lets the light of the shell through.");
		kit.part("insidebone_callus_knot", "Callus Knot", Items.BONE, "A lump grown over the place where something was held still. It has not forgotten what it held.");

		kit.armour("insidebone_trellis", "Trellis", new String[] {"Lattice Crown", "Callus Cuirass", "Knit Greaves", "Spur Boots"}, 0xE6D8C2, 1.0,
				"Bone grown in a lattice over the body, with marrow glowing in the gaps. One arm is bound in a splint of two planks and a bandage.", DEFENSE, 40, HEALTH, 25)
			.two("Marrow. +40 Defense and +25 Health.", DEFENSE, 40, HEALTH, 25)
			.four("Knit: every hit you take lays a layer of callus, 25 more Defense each, to six layers. Each layer lasts eight seconds. The sixth cracks off: everything within five blocks is cut for 300 and you mend 6% of your health. Stand still for three seconds and you mend 1% of your health every two seconds.", STRENGTH, 40)
			.always(player -> {
				double[] last = STILL.computeIfAbsent(player.getUUID(), key -> new double[4]);
				boolean moved = player.position().distanceToSqr(last[0], last[1], last[2]) > 0.8;
				last[0] = player.getX();
				last[1] = player.getY();
				last[2] = player.getZ();
				last[3] = moved ? 0 : last[3] + 1;
				if (last[3] >= 3 && Acts.every(player, "insidebone_still", 2)) {
					Acts.heal(player, 0.01);
				}
			})
			.on(1, Kit.onHurt("Knit", 0, "With the whole set worn, each hit lays a layer of callus worth 25 Defense for eight seconds. The sixth cracks off, cuts everything within five blocks for 300 and mends 6% of your health.", (player, attacker) -> {
				if (Gear.setForm(player, "insidebone_trellis") <= 0) {
					return;
				}
				long now = player.level().getGameTime();
				long[] layers = CALLUS.computeIfAbsent(player.getUUID(), key -> new long[2]);
				if (now - layers[1] > 160) {
					layers[0] = 0;
				}
				layers[0]++;
				layers[1] = now;
				if (layers[0] >= 6) {
					layers[0] = 0;
					Vec3 at = player.position();
					Gear.nearby(player.level(), at, 5, Gear.enemies(player)).forEach(each -> act.strike(player, each, 300));
					Acts.heal(player, 0.06);
					Sfx.circle(player.level(), at.add(0, 0.3, 0), 5, ParticleTypes.WHITE_ASH, 40);
					Acts.sound(player, "block.bone_block.break", 1.5, 0.6);
				} else {
					act.buff(player, "insidebone_callus", 8, DEFENSE, 25 * (int) layers[0]);
					Acts.sound(player, "block.bone_block.hit", 1.0, 0.9 + layers[0] * 0.1);
				}
			})).make();

		kit.gear("insidebone_osteotome", "Osteotome", ItemKind.SWORD, true, "A surgeon's chisel the length of an arm. It was made to take away only what was growing wrong.",
			List.of(Kit.click("Cleave", 60, 9, "A straight cut nine blocks ahead. Whatever it goes through is cut for 260 and set where it stands for a second and a half.", player -> {
				Vec3 at = player.position(), look = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				Gear.nearby(player.level(), at, 10, Gear.enemies(player)).stream().filter(each -> along(each, at, look, 10, 1.8)).forEach(each -> {
					act.strike(player, each, 260);
					if (!Gear.resistsControl(each)) {
						Acts.effect(each, MobEffects.SLOWNESS, 1.5, 6);
					}
				});
				Sfx.line(player.level(), at.add(0, 1, 0), at.add(look.scale(9)).add(0, 1, 0), ParticleTypes.CRIT, 0.5);
				Acts.sound(player, "block.bone_block.break", 1.3, 0.7);
			})), DAMAGE, 205, STRENGTH, 85, CRIT_DAMAGE, 40, SPEED, 6);
		kit.gear("insidebone_bone_saw", "Bone Saw", ItemKind.DAGGER, false, "The teeth are set so the dust falls clear. Somebody cared about the dust.",
			List.of(Kit.onHit("Open", 0, "Every third hit opens the target. It is cut for 80 a second for four seconds.", (player, target) -> {
				long[] count = SAWS.computeIfAbsent(player.getUUID(), key -> new long[1]);
				if (++count[0] >= 3) {
					count[0] = 0;
					Tasks.Handle bleed = Tasks.every(20, () -> {
						if (target.isAlive()) {
							act.strike(player, target, 80);
						}
					});
					Tasks.later(80, bleed::cancel);
					Acts.sound(player, "entity.sheep.shear", 1.2, 0.6);
				}
			})), DAMAGE, 150, STRENGTH, 70, CRIT_CHANCE, 20, CRIT_DAMAGE, 60, SPEED, 12);
		kit.gear("insidebone_reflex_hammer", "Reflex Hammer", ItemKind.MACE, false, "A small rubber triangle on a handle. Hit the right place and the whole leg answers.",
			List.of(Kit.click("Reflex", 55, 8, "Hits the nearest enemy ahead for 240 and throws it five blocks. Everything within three blocks of where it lands is cut for 150.", player -> {
				Vec3 at = player.position(), look = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				Gear.nearby(player.level(), at, 6, Gear.enemies(player)).stream().filter(each -> along(each, at, look, 6, 2.5))
					.min((a, b) -> Double.compare(a.distanceToSqr(player), b.distanceToSqr(player))).ifPresent(each -> {
						act.strike(player, each, 240);
						if (!Gear.resistsControl(each)) {
							each.setDeltaMovement(look.x * 1.6, 0.4, look.z * 1.6);
							each.needsSync = true;
						}
						Tasks.later(10, () -> Gear.nearby(player.level(), each.position(), 3, Gear.enemies(player)).forEach(near -> {
							if (near != each) {
								act.strike(player, near, 150);
							}
						}));
					});
				Acts.sound(player, "item.mace.smash_ground", 1.0, 1.4);
			})), DAMAGE, 195, STRENGTH, 100, DEFENSE, 20);
		kit.gear("insidebone_traction_splint", "Traction Splint", ItemKind.STAFF, false, "Two planks and a strap, made to pull a leg straight. It pulls whatever is nearest.",
			List.of(Kit.click("Traction", 70, 12, "Everything within nine blocks is drawn in to within two blocks of you and cut for 120.", player -> {
				Vec3 at = player.position();
				Gear.nearby(player.level(), at, 9, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 120);
					if (!Gear.resistsControl(each)) {
						Vec3 in = at.subtract(each.position());
						double reach = in.length();
						if (reach > 2) {
							Vec3 way = in.normalize().scale(Math.min(reach - 2, 7) * 0.22);
							each.setDeltaMovement(way.x, 0.25, way.z);
							each.needsSync = true;
						}
					}
				});
				Sfx.circle(player.level(), at.add(0, 0.4, 0), 9, ParticleTypes.CLOUD, 40);
				Acts.sound(player, "block.chain.hit", 1.2, 0.7);
			})), DAMAGE, 84, INTELLIGENCE, 224);
		kit.gear("insidebone_rib_bow", "Rib Bow", ItemKind.BOW, false, "A rib bent to a bow and strung with sinew. It has not let go of the shape it was.",
			List.of(Kit.swing("Splinter", 45, 7, "Three shards go out ahead in a fan. The first enemy each one meets is cut for 180.", player -> {
				Vec3 at = player.position(), look = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				for (int i = -1; i <= 1; i++) {
					double turn = i * 0.28;
					Vec3 way = new Vec3(look.x * Math.cos(turn) - look.z * Math.sin(turn), 0, look.x * Math.sin(turn) + look.z * Math.cos(turn));
					Gear.nearby(player.level(), at, 18, Gear.enemies(player)).stream().filter(each -> along(each, at, way, 18, 1.3))
						.min((a, b) -> Double.compare(a.distanceToSqr(player), b.distanceToSqr(player))).ifPresent(each -> act.strike(player, each, 180));
					Sfx.line(player.level(), at.add(0, 1.4, 0), at.add(way.scale(14)).add(0, 1.4, 0), ParticleTypes.END_ROD, 0.8);
				}
				Acts.sound(player, "entity.skeleton.shoot", 1.0, 1.3);
			})), DAMAGE, 188, STRENGTH, 78, CRIT_CHANCE, 15);

		kit.tool(ItemKind.PICKAXE, "insidebone_trepan_pick", "Trepan Pick", "It makes a small round hole and then you decide what to do about it.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "insidebone_cutter_axe", "Cutter Axe", "A bone cutter with a handle fitted. Splits along the grain and not across it.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "insidebone_curette", "Curette", "A scoop for taking out what has gone soft. The edge is ground to a lip.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "insidebone_gouge", "Gouge", "It takes a groove out of anything. The groove is tidy.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "insidebone_sinew_rod", "Sinew Rod", "A long bone and a line of sinew. What bites is red and warm.", null, INTELLIGENCE, 20);

		kit.charm("insidebone_hospital_band", "Hospital Band", Items.LEAD, "A paper wristband with a name on it that has run in the wet.",
			"While you sneak you mend 2% of your health every five seconds.", player -> {
				if (player.isShiftKeyDown() && Acts.every(player, "insidebone_band", 5)) {
					Acts.heal(player, 0.02);
				}
			}, HEALTH, 35, DEFENSE, 10);
		kit.charm("insidebone_loose_tooth", "Loose Tooth", Items.BONE, "It came out clean. Nobody has said whose it was.",
			"While you are in marrow you have 45 more Strength and 20 more Speed.", player -> {
				if (player.isInWater()) {
					act.buff(player, "insidebone_tooth", 1.5, STRENGTH, 45, SPEED, 20);
				}
			}, HEALTH, 30, STRENGTH, 15);
		kit.food("insidebone_marrow_toast", "Marrow on Toast", Items.BREAD, "Roasted in the bone and spread while it is still warm. It is richer than anything else here.", "Eat",
			"Heals 40% of your health and gives 40 more Defense for 20 seconds.", 25, player -> {
				Acts.heal(player, 0.4);
				act.buff(player, "insidebone_toast", 20, DEFENSE, 40);
			}, "minecraft:bread", 1, "minecraft:bone_meal", 1);
		kit.food("insidebone_bone_broth", "Bone Broth", Items.MUSHROOM_STEW, "Simmered a day and strained. It is clear and it tastes of something that held weight.", "Drink",
			"Heals 12% of your health and gives 60 more Strength and 15 more Speed for 30 seconds.", 40, player -> {
				Acts.heal(player, 0.12);
				act.buff(player, "insidebone_broth", 30, STRENGTH, 60, SPEED, 15);
			}, "minecraft:bowl", 1, "minecraft:bone", 2);
		kit.odd("insidebone_plaster_cast", "Plaster Cast", Items.PAPER, "A half shell of white plaster with a name signed along it. Everybody who signed has since been somewhere else.",
			Kit.click("Set", 50, 28, "Everything within six blocks is held for three seconds and cut for 110. A cast grows over you as well: you have 150 more Defense for three seconds.", player -> {
				ServerLevel level = player.level();
				Vec3 at = player.position();
				Gear.nearby(level, at, 6, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 110);
					if (!Gear.resistsControl(each)) {
						Acts.effect(each, MobEffects.SLOWNESS, 3, 7);
					}
				});
				act.buff(player, "insidebone_cast", 3, DEFENSE, 150);
				Sfx.circle(level, at.add(0, 0.3, 0), 6, ParticleTypes.WHITE_ASH, 40);
				Acts.sound(player, "block.bone_block.place", 1.2, 0.8);
			}));

		creatures(kit);
		site("insidebone_dig_face", "The Dig Face", 4, "insidebone_marrowling", "insidebone_marrowling", "insidebone_splinter");
		site("insidebone_splint", "The Splint", 2, "insidebone_splinter", "insidebone_splinter", "insidebone_marrowling");
		site("insidebone_marrow_press", "The Marrow Press", 3, "insidebone_marrowling", "insidebone_splinter", "insidebone_splinter");
		site("insidebone_light_box", "The Light Box", 2, "insidebone_splinter", "insidebone_splinter", "insidebone_marrowling");
		kit.loot("insidebone_dig_face", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("insidebone_marrow_toast", 1, 3, 0.6), Loot.rare("insidebone_hospital_band", 0.02));
		kit.loot("insidebone_splint", Loot.drop("minecraft:bone", 4, 10, 0.7), Loot.drop("insidebone_bone_broth", 1, 2, 0.5), Loot.rare("insidebone_loose_tooth", 0.02));
		kit.loot("insidebone_marrow_press", Loot.drop("minecraft:gold_nugget", 4, 12, 0.7), Loot.drop("insidebone_marrow_toast", 1, 2, 0.5));
		kit.loot("insidebone_light_box", Loot.drop("minecraft:glowstone_dust", 3, 9, 0.7), Loot.drop("insidebone_bone_broth", 1, 2, 0.5), Loot.rare("insidebone_hospital_band", 0.02));
		kit.loot("insidebone_callus_floor", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("insidebone_bone_broth", 2, 4, 0.8));
		kit.loot("insidebone_the_cut_bone", Loot.drop("insidebone_plaster_cast", 1, 1, 1.0), Loot.drop("insidebone_marrow_toast", 2, 4, 0.8));
		kit.loot("insidebone_seed_hollow", Loot.drop("minecraft:bone_meal", 3, 8, 0.7));
		kit.loot("insidebone_post", Loot.drop("insidebone_marrow_toast", 2, 4, 0.8), Loot.drop("insidebone_bone_broth", 1, 3, 0.7));
		hook();
	}

	/** Is the target on the line from {@code at} along {@code way}, within {@code reach} ahead and {@code width} either side. */
	private static boolean along(LivingEntity each, Vec3 at, Vec3 way, double reach, double width) {
		Vec3 off = each.position().subtract(at);
		double ahead = off.dot(way);
		if (ahead <= 0 || ahead > reach) {
			return false;
		}
		Vec3 side = off.subtract(way.scale(ahead));
		return Math.sqrt(side.x * side.x + side.z * side.z) <= width;
	}

	/** What happens outside any one move: digging is written down so it can be laid again, and the tally post reads that list back. */
	private void hook() {
		tally = Blk.of("cc:insidebone_tally").getBlock();
		MENDABLE.clear();
		MENDABLE.add(Blk.of("cc:insidebone_lattice").getBlock());
		MENDABLE.add(Blk.of("cc:insidebone_cortex").getBlock());
		MENDABLE.add(Blk.of("cc:insidebone_callus").getBlock());
		MENDABLE.add(Blk.of("cc:insidebone_marrow").getBlock());
		ORE_STATES.clear();
		for (Copy.Ore ore : ores()) {
			ORE_STATES.add(Blk.of("cc:" + ore.blockId()));
			MENDABLE.add(ORE_STATES.get(ORE_STATES.size() - 1).getBlock());
		}
		if (armed) {
			return;
		}
		armed = true;
		PlayerBlockBreakEvents.AFTER.register((level, player, pos, state, entity) -> {
			if (!(level instanceof ServerLevel world) || !MENDABLE.contains(state.getBlock()) || !(Copies.of(world) instanceof InsideTheBone)) {
				return;
			}
			List<long[]> held = MENDS.get().held;
			held.add(new long[] {pos.asLong(), world.getGameTime()});
			if (held.size() > 40000) {
				held.subList(0, 8000).clear();
			}
			MENDS.markDirty();
		});
		UseBlockCallback.EVENT.register((player, level, hand, hit) -> {
			if (!(level instanceof ServerLevel world) || !(player instanceof ServerPlayer who) || hand != InteractionHand.MAIN_HAND
				|| world.getBlockState(hit.getBlockPos()).getBlock() != tally || !(Copies.of(world) instanceof InsideTheBone)) {
				return InteractionResult.PASS;
			}
			tally(who, hit.getBlockPos(), world.getGameTime());
			return InteractionResult.SUCCESS;
		});
	}

	private static void hurt(ServerPlayer player, LivingEntity from, double share) {
		Damage.deal(player, from, Hit.mob(Vitals.maxHp(player) * share).knockback(0));
	}

	private void creatures(Kit kit) {
		marrowling = kit.creature(MobType.define("insidebone_marrowling", EntityTypes.ZOMBIE).name("Marrowling").hp(24).speed(0.85).every(60, mob -> {
			// It beats with the ground. A moment after it beats everything close to it is set where it stands.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 49) {
				ServerLevel level = (ServerLevel) mob.level();
				Vec3 at = mob.position();
				Telegraph.circle(level, at, 3.2, 26, MARROW).onFire(() -> {
					level.getEntitiesOfClass(ServerPlayer.class, mob.getBoundingBox().inflate(3.2, 2, 3.2)).stream().filter(near -> near.distanceToSqr(at) <= 3.2 * 3.2 + 1).forEach(near -> {
						hurt(near, mob, 0.06);
						Acts.effect(near, MobEffects.SLOWNESS, 1.5, 6);
					});
				});
				Acts.sound(mob, "entity.warden.heartbeat", 1.2, 0.9);
			}
		}), Look.suit("insidebone_marrowling").withHead());
		splinter = kit.creature(MobType.define("insidebone_splinter", EntityTypes.ZOMBIE).name("Splinter").hp(20).speed(0.9).every(100, mob -> {
			// It drops a shard where you are going and not where you are. Turn.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 256) {
				ServerLevel level = (ServerLevel) mob.level();
				Vec3 ahead = player.position().add(player.getDeltaMovement().x * 22, 0, player.getDeltaMovement().z * 22);
				Telegraph.circle(level, ahead, 2.2, 28, BONE).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(ahead) <= 2.2) {
						hurt(player, mob, 0.08);
					}
				});
				Acts.sound(mob, "entity.skeleton.shoot", 1.0, 0.7);
			}
		}), Look.suit("insidebone_splinter").withHead());
		MobType setter = kit.creature(MobType.define("insidebone_setter", EntityTypes.VINDICATOR).name("Setter").hp(46).speed(1.0).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:iron_axe").every(40, mob -> {
				// It watches who has stopped. Anyone that has not moved in two seconds is set where they stand.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 256) {
					Vec3 was = WATCHED.put(mob, player.position());
					if (was != null && was.distanceToSqr(player.position()) < 1.0) {
						ServerLevel level = (ServerLevel) mob.level();
						Vec3 at = player.position();
						Telegraph.circle(level, at, 2.4, 30, KNIT).onFire(() -> {
							if (player.isAlive() && player.position().distanceTo(at) <= 2.4) {
								hurt(player, mob, 0.11);
								Acts.effect(player, MobEffects.SLOWNESS, 2.5, 5);
							}
						});
						Acts.sound(mob, "block.bone_block.hit", 1.3, 0.6);
					}
				}
			}), Look.suit("insidebone_setter").withHead());
		local(marrowling, 6);
		local(splinter, 4);
		hunter(setter);
		body = kit.creature(CopyBoss.body("insidebone_callus", "The Callus", EntityTypes.ZOMBIE, 3.2), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new TheCallus(this, level, centre, participants);
	}

	/**
	 * The Callus: a lump of bone grown over an old break, round the doorway. It sets people where they stand, grows out across the floor in
	 * bands and drops a cross of planks on one of them. In the second half it watches for anyone who stops.
	 */
	private static final class TheCallus extends CopyBoss {
		TheCallus(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("insidebone_loose_tooth", 0.06), rare("insidebone_hospital_band", 0.06));
			basicAttack(pct(9), 1.8);
			move(knit(), 1.6, 12);
			move(growOver(), 1.7, 14);
			move(splint(), 1.5, 13);
			move(circles("Osteon", KNIT, 3.0, 13, Blk.of("cc:insidebone_lattice"), target -> {
				List<Vec3> spots = round(boss().position(), 5, 8, boss().getRandom().nextDouble() * 6);
				spots.add(target.position());
				return spots;
			}), 1.4, 10);
			move(lanes("Strut", BONE, 2.2, 15, target -> {
				Vec3 way = com.civilcraft.slayer.Kit.flat(target.position().subtract(boss().position()));
				return List.of(boss().position(), boss().position().add(way.scale(30)));
			}), 1.4, 9);
			move(stay().fromPhase(2), 1.8, 18);
			phase(0.6, () -> {
				say("&7Something under the bone turns over. It is the pulse and it is faster.");
				call(marrowling, 2, 10);
			});
			phase(0.3, () -> {
				say("&7The lump is the size it was when it set. It has gone on setting.");
				call(splinter, 2, 10);
			});
		}

		/** A ring under everyone, one after the other. Anyone it lands on is set where they stand for a moment and cut. */
		private Move knit() {
			return Move.of("Knit", (fight, target, windup) -> {
				List<Vec3> spots = everyone();
				for (int i = 0; i < spots.size(); i++) {
					Vec3 at = spots.get(i);
					Telegraph mark = Telegraph.circle(level(), at, 3.5, windup + i * 15, KNIT);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(14), 0.2, at).forEach(who -> Acts.effect(who, MobEffects.SLOWNESS, 2.5, 6));
						Sfx.burst(level(), at.add(0, 1, 0), ParticleTypes.WHITE_ASH, 30, 0.2);
						Acts.sound(boss(), "block.bone_block.break", 2, 0.5);
					});
				}
			});
		}

		/** Three bands of bone go out across the floor one after the other with narrow bare ground between them. Stand in the gaps. */
		private Move growOver() {
			return Move.of("Grow Over", (fight, target, windup) -> {
				Vec3 at = boss().position();
				double[][] bands = {{4, 7.5}, {9.5, 13}, {15, 18.5}};
				for (int i = 0; i < bands.length; i++) {
					Telegraph mark = Telegraph.ring(level(), at, bands[i][0], bands[i][1], windup + i * 16, BONE);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(16), 0.8, at);
						Acts.sound(boss(), "block.bone_block.break", 2, 0.7);
					});
				}
			});
		}

		/** Two planks fall across the one it picked, the second a moment after the first. The place where they cross is hit by both. */
		private Move splint() {
			return Move.of("Splint", (fight, target, windup) -> {
				Vec3 at = target.position();
				Vec3 way = com.civilcraft.slayer.Kit.flat(at.subtract(boss().position()));
				Vec3 across = new Vec3(-way.z, 0, way.x);
				Vec3[][] planks = {{at.subtract(way.scale(12)), at.add(way.scale(12))}, {at.subtract(across.scale(12)), at.add(across.scale(12))}};
				for (int i = 0; i < planks.length; i++) {
					Vec3 from = planks[i][0], to = planks[i][1];
					Telegraph mark = Telegraph.line(level(), from, to, 2.6, windup + i * 18, BONE);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(15), 0.4, at);
						Sfx.line(level(), from.add(0, 0.6, 0), to.add(0, 0.6, 0), ParticleTypes.CRIT, 0.8);
						Acts.sound(boss(), "block.bone_block.break", 2, 0.5);
					});
				}
			});
		}

		/** In the second half. Whoever has not moved since it began gets a ring where they stand. Keep walking. */
		private Move stay() {
			return Move.of("Stay Set", (fight, target, windup) -> {
				Map<LivingEntity, Vec3> started = new HashMap<>();
				for (ServerPlayer who : present()) {
					started.put(who, who.position());
					Telegraph mark = Telegraph.circle(level(), who.position(), 2.4, windup, MARROW);
					fight.mark(mark, () -> {
					});
				}
				Acts.sound(boss(), "entity.warden.heartbeat", 3, 0.6);
				Tasks.later(windup, () -> started.forEach((who, spot) -> {
					if (who instanceof ServerPlayer player && player.isAlive() && player.position().distanceToSqr(spot) < 2.0) {
						hurt(player, boss(), pct(24) / Math.max(1, Vitals.maxHp(player)));
						Acts.effect(player, MobEffects.SLOWNESS, 3, 6);
						Sfx.burst(level(), player.position().add(0, 1, 0), ParticleTypes.WHITE_ASH, 30, 0.2);
					}
				}));
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState bone = Blk.of("cc:insidebone_cortex"), knit = Blk.of("cc:insidebone_callus"), pale = Blk.of("bone_block[axis=y]"), red = Blk.of("cc:insidebone_marrow"),
				dark = Blk.of("black_concrete");
			Body lump = Body.on(boss())
				.block(pale, 0, 1.0, 0, 9, 2, 9).block(bone, 0, 2.6, 0, 7.5f, 1.8f, 7.5f).block(knit, 0, 3.9, 0, 5.6f, 1.6f, 5.6f).block(bone, 0, 4.9, 0, 3.4f, 1.0f, 3.4f)
				.block(red, 0, 2.3, 0, 9.2f, 0.35f, 9.2f)
				.block(pale, 3.6, 3.0, 2.4, 2.2f, 2.4f, 2.2f).block(pale, -3.4, 2.6, -2.8, 2.6f, 2.6f, 2.6f).block(knit, 1.0, 5.7, -3.0, 2.0f, 1.6f, 2.0f)
				.block(knit, -2.4, 4.8, 2.6, 1.8f, 1.8f, 1.8f)
				.block(dark, 4.52, 1.4, 0, 0.2f, 2.2f, 1.6f).block(pale, 4.5, 2.7, 0, 0.5f, 0.4f, 2.4f);
			lump.start();
			onCleanup(lump::stop);
		}
	}
}
