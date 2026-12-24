package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.gather.Fishing;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.ItemTags;
import com.civilcraft.items.Rarity;
import com.civilcraft.items.Source;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.mobs.Loot;
import com.civilcraft.mobs.MobType;
import com.civilcraft.mobs.boss.Move;
import com.civilcraft.mobs.look.Look;
import com.civilcraft.slayer.Body;
import com.civilcraft.stats.Vitals;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Telegraph;
import com.civilcraft.vfx.Xf;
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
import com.civilcraft.world.copies.piece.Liner;
import com.civilcraft.world.copies.piece.SetPiece;
import com.civilcraft.world.structure.SiteLoot;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.Filterable;
import net.minecraft.world.Container;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.WrittenBookContent;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.LecternBlock;
import net.minecraft.world.level.block.entity.LecternBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.phys.Vec3;

/**
 * Copy B12, The Maiden Voyage. Subject: one brochure for a liner's first crossing, left on a seat in the launch copy. The sea is
 * calm and it is night, with a full moon laying a road on the water and a line of harbour lights ahead that never gets nearer. The
 * liner lies in it, 900 long, drawn as the brochure drew her with her port side open. Round her are low isles with quays on them
 * and long sandbars to wade along. The one thing only this copy does is the crossing: fishing off the rail on a different deck or in
 * a different watch brings up different fish, the cabin doors are iron and open to the Purser's keys one at a time and each trunk
 * holds what its passenger packed.
 */
public final class Voyage extends Copy {
	private static final String[] PARTS = {"night_sea", "painted_shoals", "quay_isles", "cigar_reach"};
	private static final String[] SURNAMES = {"Ashby", "Bellweather", "Coldwell", "Dunmore", "Everard", "Fenwick", "Garrow", "Hollin", "Ingram", "Jessop", "Kettle", "Lowther",
		"Marrick", "Netherby", "Orme", "Pargeter", "Quill", "Rudd", "Sallow", "Tolliver", "Underhill", "Vane", "Whitlock", "Yarrow"};
	private static final String[] WATCHES = {"first watch", "second watch", "middle watch", "morning watch", "forenoon watch", "afternoon watch"};
	private static final int GOLD = 0xE8C060;
	private static final int CREAM = 0xF4EAD0;
	/** The landing isle's middle and the ship's, from the land that was made last. */
	private static final int[] SITE = new int[4];
	private static final Map<UUID, Integer> GONGS = new HashMap<>();
	private static SetPiece ship;
	private static Acts acts;
	private static MobType steward;
	private static MobType stoker;
	private static MobType bandsman;
	private static MobType body;
	private static boolean hooked;

	public Voyage() {
		super(Letter.B, 12, "The Maiden Voyage", 0x1F3556);
	}

	@Override
	public String subject() {
		return "one brochure for a liner's first crossing, left on a seat in A-12. Ship as illustrated";
	}

	@Override
	public String arrival() {
		return "Reading: warm. Salt and cigar smoke. Something very large is humming.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:voyage_ballast", "cc:voyage_teak", "cc:voyage_shoal");
	}

	@Override
	public String bossPlace() {
		return "voyage_strongroom";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Sea(seed);
	}

	@Override
	public BlockPos arrivalHint() {
		return SITE[2] == 0 ? null : new BlockPos(SITE[2], 0, SITE[3]);
	}

	// the sea

	/**
	 * Night sea over a bed at 60 with the water 14 above it. Isles in cells 240 across, each with a flat top two blocks above the
	 * water, a skirt of shallows round it and a pale rim. Sandbars of wading depth run between them. The liner lies off the
	 * landing isle with a pier from her gangway to it.
	 */
	private static final class Sea extends Land {
		private static final int BASE = 60;
		private static final int WATER = BASE + Liner.WATER;
		private static final int ISLE = BASE + Liner.FLOOR[1];
		private static final int WADE = WATER - 1;
		private final BlockState bedrock = b("bedrock"), ballast = b("cc:voyage_ballast"), teak = b("cc:voyage_teak"), shoal = b("cc:voyage_shoal"), water = b("water"),
			grass = b("grass_block"), dirt = b("dirt"), tuft = b("short_grass"), fern = b("fern"), fence = b("spruce_fence"), post = b("dark_oak_fence"), lantern = b("lantern"),
			palm = b("jungle_log[axis=y]"), fronds = b("jungle_leaves[persistent=true]"), chair = b("birch_stairs[facing=west]"), barrel = b("barrel[facing=up]");
		private final SetPiece liner;

		Sea(long seed) {
			super(seed);
			liner = Liner.liner(seed, BASE);
			BlockPos isle = liner.zone("isle");
			SITE[0] = liner.x;
			SITE[1] = liner.z;
			SITE[2] = isle.getX();
			SITE[3] = isle.getZ();
			ship = liner;
		}

		@Override
		public int seaLevel() {
			return WATER + 1;
		}

		@Override
		public List<SetPiece> pieces() {
			return List.of(liner);
		}

		/** The sandbars: where a ridge of noise is high the bed climbs to wading depth. */
		private double bar(int x, int z) {
			double ridge = Noise.ridge(seed ^ 5, x, z, 330) * (0.7 + 0.3 * Noise.at(seed ^ 6, x, z, 700));
			return Noise.step(0.72, 0.92, ridge);
		}

		/** How much of an isle a spot is: 1 on the flat top, 0 outside its rim, and the skirt of shallows past that in {@code skirt}. */
		private double[] isle(int x, int z) {
			Noise.Cell cell = Noise.cell(seed ^ 11, x, z, 240);
			double top = 0, skirt = 0;
			if (cell.roll(1) < 0.8) {
				double radius = 58 + 48 * cell.roll(2);
				top = 1 - Noise.step(0.74 * radius, radius, cell.distance());
				skirt = 1 - Noise.step(radius, 1.7 * radius, cell.distance());
			}
			return new double[] {top, skirt};
		}

		/** The bed: wading depth on the bars and under the skirts of the isles, and flat at the ship's own depth for as far as her ground is made to her. */
		private int own(int x, int z) {
			double[] isle = isle(x, z);
			double bed = BASE + 0.8 * Noise.layers(seed ^ 3, x, z, 90, 2);
			bed = Noise.mix(bed, WADE - 1, bar(x, z));
			bed = Noise.mix(bed, WADE - 1, isle[1]);
			bed = Noise.mix(bed, ISLE, isle[0]);
			double away = Noise.step(liner.apron, liner.apron + 70, liner.outside(x, z));
			return (int) Math.round(Noise.mix(BASE, bed, away));
		}

		@Override
		public int surface(int x, int z) {
			return Math.max(liner.surface(x, z, own(x, z)), Liner.isleSurface(liner, x, z));
		}

		@Override
		public int biome(int x, int z) {
			double[] isle = isle(x, z);
			if (isle[1] > 0.05) {
				return 2;
			}
			if (bar(x, z) > 0.2 || liner.outside(x, z) < 40 && Liner.isleSurface(liner, x, z) < 0) {
				return 1;
			}
			return Noise.cell(seed ^ 21, x, z, 520).roll(1) < 0.5 ? 0 : 3;
		}

		@Override
		public void column(Column c) {
			int top = own(c.x, c.z);
			c.set(c.minY, bedrock);
			c.fill(c.minY + 1, top - 4, ballast);
			boolean dry = top > WATER;
			double[] isle = isle(c.x, c.z);
			boolean boards = dry && isle[0] > 0.2 && Math.floorMod(c.x + c.z, 24) < 3;
			BlockState skin = dry ? boards ? teak : Noise.at(seed ^ 9, c.x, c.z, 36) > 0.25 ? grass : shoal : top >= WADE - 3 ? shoal : ballast;
			c.fill(top - 3, top - 1, dry ? skin == grass ? dirt : shoal : skin == shoal ? shoal : ballast);
			c.set(top, skin);
			if (top < WATER) {
				c.fill(top + 1, WATER, water);
			}
			markers(c, top);
		}

		/** A post with a lantern stands out of the water at some points along the sandbars, so the way is lit. */
		private void markers(Column c, int top) {
			if (top < WATER - 1 || top > WATER || Math.floorMod(c.x, 28) != 0 || Math.floorMod(c.z, 28) != 0 || bar(c.x, c.z) < 0.5) {
				return;
			}
			c.fill(top + 1, WATER + 4, post);
			c.set(WATER + 5, lantern);
		}

		@Override
		public void dress(Dresser d) {
			d.scatter(1.6, 2, (x, y, z) -> d.patch(x, y, z, 6, 12, tuft));
			d.scatter(0.6, 2, (x, y, z) -> d.patch(x, y, z, 5, 6, fern));
			d.scatter(0.5, 2, (x, y, z) -> {
				int height = d.range(5, 9);
				d.post(x, y, z, height, palm);
				d.blob(x, y + height, z, 3.2, 1.3, 3.2, 0.4, true, fronds);
			});
			d.scatter(0.12, 2, (x, y, z) -> {
				d.post(x, y, z, 4, fence);
				d.set(x, y + 4, z, lantern);
			});
			d.scatter(0.08, 2, (x, y, z) -> {
				d.set(x, y, z, chair);
				d.set(x + 2, y, z, chair);
			});
			d.scatter(0.05, 2, (x, y, z) -> d.set(x, y, z, barrel));
		}
	}

	// once a second

	/**
	 * Once a second for each person. The harbour lights go out and come back, the dinner gong sounds and every plate steams, a label
	 * hangs in the air by somebody, the key in the hand opens the cabin door beside it, the brochure and the passenger list are laid
	 * out where the subject and the post are, and the way into the bath smells of bread.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		SetPiece liner = ship;
		if (liner == null) {
			return;
		}
		long now = level.getGameTime();
		Vec3 here = player.position();
		harbour(player, level, now);
		dress(level, player, liner);
		if (!Liner.over(liner, here.x, here.z)) {
			return;
		}
		keys(player, level, liner);
		int roll = level.getRandom().nextInt(1000);
		if (roll < 2) {
			gong(player, level, liner);
		} else if (roll < 4) {
			label(player, level);
		}
		BlockPos thin = liner.zone("thin");
		if (thin != null && player.blockPosition().distSqr(thin) < 900) {
			Sfx.burst(level, Vec3.atCenterOf(thin).add(0, 0.6, 0), ParticleTypes.END_ROD, 3, 0.03);
			if (player.blockPosition().distSqr(thin) < 100 && Acts.every(player, "voyage_bread", 40)) {
				Txt.actionBar(player, "&7Warm air comes up through the floor. It smells of bread.");
			}
		}
	}

	/** A line of harbour lights on the horizon ahead of the ship. They go out one by one and come back on, and are never any nearer. */
	private static void harbour(ServerPlayer player, ServerLevel level, long now) {
		Vec3 here = player.position();
		long phase = Math.floorMod(now, 6000L);
		for (int i = 0; i < 21; i++) {
			if (phase >= 300 + i * 30L && phase < 900 + i * 30L) {
				continue;
			}
			double a = -0.9 + 0.09 * i;
			double x = here.x + Math.cos(a) * 240, z = here.z + Math.sin(a) * 240;
			level.sendParticles(player, new DustParticleOptions(0xFFD27A, 3.5f), false, true, x, Sea.WATER + 6 + (i % 3), z, 1, 0, 0, 0, 0);
		}
	}

	/** The gong goes and every plate in the saloon has something on it, steaming. */
	private static void gong(ServerPlayer player, ServerLevel level, SetPiece liner) {
		List<BlockPos> plates = Liner.plates(liner, player.getX(), player.getZ(), 40);
		if (plates.isEmpty() || Liner.deckAt(liner, player.getY()) != 4) {
			return;
		}
		Acts.sound(level, player.position(), "block.bell.use", 2.0, 0.5);
		for (BlockPos plate : plates) {
			Sfx.burst(level, Vec3.atCenterOf(plate).add(0, 0.3, 0), ParticleTypes.CAMPFIRE_COSY_SMOKE, 1, 0.01);
		}
		Txt.actionBar(player, "&7A gong. Every plate in the saloon has been served.");
	}

	/** A printed label hangs in the air a few blocks ahead for a few seconds. */
	private static void label(ServerPlayer player, ServerLevel level) {
		Vec3 at = player.getEyePosition().add(player.getLookAngle().scale(4)).add(0, 0.5, 0);
		Scene scene = Scene.at(level, at);
		scene.add(Displays.billboard(Displays.fullBright(Displays.text(Component.literal("Every Comfort"), Xf.at(0, 0, 0).scale(1.4f))),
			net.minecraft.world.entity.Display.BillboardConstraints.CENTER));
		scene.lifetime(160).start();
	}

	// keys, cabins and trunks

	/** A cabin key in the hand opens the nearest iron door within three blocks, once, and the trunk behind it is filled with what was packed. */
	private void keys(ServerPlayer player, ServerLevel level, SetPiece liner) {
		ItemStack held = player.getMainHandItem();
		if (!"voyage_cabin_key".equals(CustomItems.idOf(held))) {
			return;
		}
		BlockPos at = player.blockPosition(), best = null;
		double bestDistance = Double.MAX_VALUE;
		for (BlockPos pos : BlockPos.betweenClosed(at.offset(-3, -2, -3), at.offset(3, 2, 3))) {
			BlockState state = level.getBlockState(pos);
			if (state.is(Blocks.IRON_DOOR) && state.getValue(DoorBlock.HALF) == DoubleBlockHalf.LOWER && !state.getValue(DoorBlock.OPEN) && pos.distSqr(at) < bestDistance) {
				best = pos.immutable();
				bestDistance = pos.distSqr(at);
			}
		}
		if (best == null) {
			return;
		}
		BlockState lower = level.getBlockState(best);
		level.setBlock(best, lower.setValue(DoorBlock.OPEN, true), Block.UPDATE_ALL);
		BlockState upper = level.getBlockState(best.above());
		if (upper.is(Blocks.IRON_DOOR)) {
			level.setBlock(best.above(), upper.setValue(DoorBlock.OPEN, true), Block.UPDATE_ALL);
		}
		if (!player.isCreative()) {
			held.shrink(1);
		}
		Acts.sound(level, Vec3.atCenterOf(best), "block.iron_door.open", 1.2, 0.8);
		int deck = Liner.deckAt(liner, best.getY());
		String table = deck <= 2 ? "voyage_trunk_third" : deck <= 4 ? "voyage_trunk_second" : "voyage_trunk_first";
		String class_ = deck <= 2 ? "third class" : deck <= 4 ? "second class" : "first class";
		BlockPos trunk = null;
		double nearest = Double.MAX_VALUE;
		for (BlockPos pos : BlockPos.betweenClosed(best.offset(-7, 0, -7), best.offset(7, 2, 7))) {
			if (level.getBlockState(pos).is(Blocks.BARREL) && pos.distSqr(best) < nearest) {
				trunk = pos.immutable();
				nearest = pos.distSqr(best);
			}
		}
		int cabin = 100 * Math.max(1, deck) + Math.floorMod(best.getX() * 7 + best.getZ() * 3, 90);
		String name = SURNAMES[Math.floorMod(best.getX() * 31 + best.getZ() * 17 + deck, SURNAMES.length)];
		if (trunk != null && level.getBlockEntity(trunk) instanceof Container container && container.isEmpty()) {
			SiteLoot.fill(container, table, table, level.getRandom());
			Txt.actionBar(player, "&7The key turns. Cabin " + cabin + ", " + class_ + ". The trunk is marked " + name + " and it is packed.");
		} else {
			Txt.actionBar(player, "&7The key turns. Cabin " + cabin + ", " + class_ + ". The trunk has been opened already.");
		}
	}

	// the brochure, the passenger list and the post

	/** The first time anyone comes near the subject and the post, what is to be found there is put out. */
	private void dress(ServerLevel level, ServerPlayer player, SetPiece liner) {
		BlockPos subject = liner.zone("subject");
		if (subject != null && near(player, subject, 20)) {
			BlockPos lectern = subject.offset(0, 0, 0);
			if (level.isLoaded(lectern) && !level.getBlockState(lectern).is(Blocks.LECTERN)) {
				level.setBlock(lectern, Blocks.LECTERN.defaultBlockState().setValue(LecternBlock.FACING, net.minecraft.core.Direction.SOUTH).setValue(LecternBlock.HAS_BOOK, true), Block.UPDATE_ALL);
				if (level.getBlockEntity(lectern) instanceof LecternBlockEntity block) {
					block.setBook(book("The Maiden Voyage", List.of(
						"THE MAIDEN VOYAGE. Ten decks of every comfort. Nine hundred feet of sea-going splendour. Ship as illustrated.",
						"THE GRAND STAIRCASE. Rise beneath a dome of glass to the sound of an orchestra. The orchestra is not shown. It is understood.",
						"THE DINING SALOON. Seats two thousand. Laid every night. Please do not ask for whom.",
						"THE CROSSING. Departs on the evening tide and arrives on the morning one. The management regrets that the morning is not yet shown.")));
				}
				level.setBlock(subject.offset(2, 0, 0), Blk.of("birch_stairs[facing=west]"), Block.UPDATE_ALL);
				level.setBlock(subject.offset(-2, 0, 0), Blk.of("birch_stairs[facing=east]"), Block.UPDATE_ALL);
				level.setBlock(subject.offset(0, 0, 2), Blk.of("barrel[facing=up]"), Block.UPDATE_ALL);
				if (level.getBlockEntity(subject.offset(0, 0, 2)) instanceof Container container) {
					SiteLoot.fill(container, "voyage_purser_desk", "voyage_purser_desk", level.getRandom());
				}
				level.setBlock(subject.offset(0, 4, 0), Blk.of("lantern[hanging=true]"), Block.UPDATE_ALL);
			}
		}
		BlockPos post = liner.zone("post");
		if (post != null && near(player, post, 14)) {
			BlockPos lectern = post.offset(1, 0, 0);
			if (level.isLoaded(lectern) && !level.getBlockState(lectern).is(Blocks.LECTERN)) {
				level.setBlock(lectern, Blocks.LECTERN.defaultBlockState().setValue(LecternBlock.FACING, net.minecraft.core.Direction.SOUTH).setValue(LecternBlock.HAS_BOOK, true), Block.UPDATE_ALL);
				if (level.getBlockEntity(lectern) instanceof LecternBlockEntity block) {
					block.setBook(book("Passenger List", List.of("PASSENGER LIST. Written in by hand as each came aboard. We were to dine at eight. We have dined.", names(0))));
				}
				level.setBlock(post.offset(3, 0, 0), Blk.of("chest[facing=west]"), Block.UPDATE_ALL);
				if (level.getBlockEntity(post.offset(3, 0, 0)) instanceof Container container) {
					SiteLoot.fill(container, "voyage_post", "voyage_post", level.getRandom());
				}
			}
		}
	}

	private static boolean near(ServerPlayer player, BlockPos at, int range) {
		return Math.abs(player.getX() - at.getX()) < range && Math.abs(player.getZ() - at.getZ()) < range && Math.abs(player.getY() - at.getY()) < 10;
	}

	/** Four names and cabins, from a count: the list on the lectern is longer every time it is opened. */
	private static String names(int from) {
		StringBuilder out = new StringBuilder();
		for (int i = from; i < from + 4; i++) {
			out.append(i % 2 == 0 ? "Mr " : "Mrs ").append(SURNAMES[Math.floorMod(i * 7 + 3, SURNAMES.length)]).append(", cabin ").append(100 + Math.floorMod(i * 37, 800)).append(".\n");
		}
		return out.toString();
	}

	private static ItemStack book(String title, List<String> pages) {
		ItemStack stack = new ItemStack(Items.WRITTEN_BOOK);
		List<Filterable<Component>> text = pages.stream().map(page -> Filterable.passThrough((Component) Component.literal(page))).toList();
		stack.set(DataComponents.WRITTEN_BOOK_CONTENT, new WrittenBookContent(Filterable.passThrough(title), "unsigned", 0, text, true));
		return stack;
	}

	/** Opening the lectern at the post puts four more names on the list. */
	private static InteractionResult openList(net.minecraft.world.entity.player.Player player, net.minecraft.world.level.Level world, InteractionHand hand, net.minecraft.world.phys.BlockHitResult hit) {
		if (!(world instanceof ServerLevel level) || hand != InteractionHand.MAIN_HAND || ship == null || !(Copies.of(level) instanceof Voyage)) {
			return InteractionResult.PASS;
		}
		BlockPos post = ship.zone("post");
		if (post == null || !hit.getBlockPos().equals(post.offset(1, 0, 0)) || !(level.getBlockEntity(hit.getBlockPos()) instanceof LecternBlockEntity block)) {
			return InteractionResult.PASS;
		}
		WrittenBookContent content = block.getBook().get(DataComponents.WRITTEN_BOOK_CONTENT);
		if (content == null) {
			return InteractionResult.PASS;
		}
		List<String> pages = new ArrayList<>(content.pages().stream().map(page -> page.raw().getString()).toList());
		int listed = Math.max(0, (pages.size() - 2) * 4 + (pages.getLast().split("\n").length)) + 4;
		if (pages.size() > 40) {
			return InteractionResult.PASS;
		}
		pages.add(names(listed));
		block.setBook(book("Passenger List", pages));
		return InteractionResult.PASS;
	}

	// fishing

	/** Fish for each deck and watch. */
	private static void hooked() {
		if (hooked) {
			return;
		}
		hooked = true;
		UseBlockCallback.EVENT.register(Voyage::openList);
		Fishing.CATCH.register(fish -> {
			ServerPlayer player = fish.player();
			if (fish.lava() || fish.treasure() || !(Copies.of(player.level()) instanceof Voyage) || ship == null) {
				return;
			}
			int deck = Liner.over(ship, player.getX(), player.getZ()) ? Liner.deckAt(ship, player.getY()) : -1;
			int watch = (int) (Math.floorMod(player.level().getGameTime(), 24000L) / 4000);
			String id = switch (deck < 0 ? 3 : deck <= 3 ? 0 : deck <= 8 ? 1 : 2) {
				case 0 -> "voyage_bilge_eel";
				case 1 -> "voyage_saloon_bream";
				case 2 -> watch < 3 ? "voyage_gilt_herring" : "voyage_moon_cod";
				default -> watch >= 3 ? "voyage_moon_cod" : null;
			};
			boolean rod = "voyage_rail_rod".equals(CustomItems.idOf(player.getMainHandItem()));
			if (id != null && player.level().getRandom().nextInt(100) < (rod ? 70 : 45)) {
				ItemStack stack = Loot.resolve(id, 1);
				if (stack != null) {
					fish.loot().add(stack);
					Txt.actionBar(player, "&7The " + WATCHES[watch] + ". Something on the line is not from the sea.");
				}
			}
		});
	}

	// what is made here

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		hooked();
		kit.block("voyage_ballast", "Ship's Ballast", 1.8, 0, "Grey shingle laid in the bottom of a hull to keep it level. It has kept the sea bed level too.");
		kit.block("voyage_teak", "Deck Teak", 1.0, 0, "Honey boards caulked black between. Somebody scrubs them every morning and nobody is seen doing it.");
		kit.block("voyage_shoal", "Painted Sand", 0.5, 0, "Pale sand laid on in long strokes. You can see which way the brush went.");
		kit.ore("voyage_rivetite", "Rivetite", 0, -20, 72, 0, Items.RAW_IRON, "Dull iron with round heads standing out of it in rows. It holds whatever is next to it and asks no questions.");
		kit.ore("voyage_portglass", "Portglass", 1, -45, 62, 3, Items.PRISMARINE_SHARD, "Thick green glass in a brass ring with the sea in it. It is lit from inside and nobody is in.");
		kit.ore("voyage_saloon_silver", "Saloon Silver", 2, -64, 48, 1, Items.IRON_NUGGET, "Silver polished by a thousand napkins. It shows a table laid for four.");
		kit.ore("voyage_keelstone", "Keelstone", 3, -64, 22, 0, Items.COAL, "Black stone from the very bottom of the hull. It is heavy in the way of a thing that keeps something upright.");
		kit.part("voyage_key_ring", "Purser's Key Ring", Items.TRIPWIRE_HOOK, "A ring the size of a cartwheel hung with every key on the ship. None is labelled. The Purser knows them all.");

		kit.armour("voyage_liner", "Liner Plate", new String[] {"Funnel Cap", "Porthole Plate", "Waterline Greaves", "Deck Shoes"}, 0x1F3556, 1.0,
				"Navy plate with a polished cream rail round the shoulders and a row of lit portholes down the chest. A red line runs round the knees where a waterline would be. The helmet is a red and black funnel with a plume of painted smoke.", STRENGTH, 20, HEALTH_REGEN, 10)
			.two("Riveted. +45 Defense and +15 Health.", DEFENSE, 45, HEALTH, 15)
			.four("Running Lights: the portholes light. Every enemy within twelve blocks glows. While one does you have 20 more Speed.", STRENGTH, 30)
			.always(player -> {
				if (Acts.every(player, "voyage_liner_lights", 20)) {
					List<net.minecraft.world.entity.LivingEntity> near = Gear.nearby(player.level(), player.position(), 12, Gear.enemies(player));
					near.forEach(each -> Acts.effect(each, MobEffects.GLOWING, 2, 0));
					if (!near.isEmpty()) {
						act.buff(player, "voyage_liner_lights", 2, SPEED, 20);
					}
				}
			})
			.on(1, Kit.onHurt("Watertight Door", 14, "With the whole set worn, a hit after fourteen quiet seconds shuts a door. Everything within five blocks is slowed hard for two seconds and you have 100 more Defense for four seconds.", (player, attacker) -> {
				if (Gear.setForm(player, "voyage_liner") <= 0) {
					return;
				}
				Vec3 at = player.position();
				Gear.nearby(player.level(), at, 5, Gear.enemies(player)).forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Gear.slow(each, 90, 40);
					}
				});
				act.buff(player, "voyage_watertight", 4, DEFENSE, 100);
				Sfx.circle(player.level(), at.add(0, 0.3, 0), 5, ParticleTypes.CLOUD, 30);
				Acts.sound(player, "block.iron_door.close", 1.4, 0.6);
			})).make();

		kit.gear("voyage_master_key", "Master Key", ItemKind.SWORD, true, "A key as long as an arm, cut to fit a lock on every deck. It turns in anything and does not like to be asked what it opens.",
			List.of(Kit.click("Turn the Key", 60, 9, "A line of light runs fourteen blocks. Everything it crosses is cut for 260 and slowed hard for two seconds.", player -> {
				act.lance(player, GOLD, 14, 3, 260).forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Gear.slow(each, 80, 40);
					}
				});
				Acts.sound(player, "block.iron_door.open", 1.2, 0.7);
			})), DAMAGE, 205, STRENGTH, 85, CRIT_DAMAGE, 40, SPEED, 6);
		kit.gear("voyage_dinner_gong", "Dinner Gong", ItemKind.MACE, false, "Brass on a stand with a padded mallet for a stick. It was rung every night at the same minute and dinner was always ready.",
			List.of(Kit.onHit("Gong", 0, "Every fourth hit rings the gong. Everything within five blocks of you is cut for 210 and slowed hard for two seconds.", (player, target) -> {
				int n = GONGS.merge(player.getUUID(), 1, Integer::sum);
				if (n >= 4) {
					GONGS.put(player.getUUID(), 0);
					Gear.nearby(player.level(), player.position(), 5, Gear.enemies(player)).forEach(each -> {
						act.strike(player, each, 210);
						if (!Gear.resistsControl(each)) {
							Gear.slow(each, 85, 40);
						}
					});
					Sfx.circle(player.level(), player.position().add(0, 0.3, 0), 5, ParticleTypes.NOTE, 24);
					Acts.sound(player, "block.bell.use", 1.6, 0.5);
				}
			})), DAMAGE, 230, STRENGTH, 70, DEFENSE, 25);
		kit.gear("voyage_line_thrower", "Line Thrower", ItemKind.BOW, false, "A short gun that throws a line across a gap so that a rope can be carried over to somebody. It has been loaded for a long time and it throws very well.",
			List.of(Kit.swing("Throw the Line", 40, 8, "The line flies to the enemy you are aiming at within twenty four blocks. It is cut for 250 and hauled in to you.", player -> {
				net.minecraft.world.entity.LivingEntity target = Gear.aimedEnemy(player, 24);
				if (target == null) {
					return;
				}
				act.strike(player, target, 250);
				if (!Gear.resistsControl(target)) {
					Vec3 in = player.position().subtract(target.position()).multiply(1, 0, 1).normalize();
					target.setDeltaMovement(in.x * 1.1, 0.3, in.z * 1.1);
					target.needsSync = true;
				}
				Sfx.line(player.level(), player.getEyePosition(), target.position().add(0, 1, 0), ParticleTypes.CRIT, 0.8);
				Acts.sound(player, "entity.fishing_bobber.throw", 1.2, 0.6);
			})), DAMAGE, 170, STRENGTH, 70, CRIT_CHANCE, 15, CRIT_DAMAGE, 60);
		kit.gear("voyage_boat_hook", "Boat Hook", ItemKind.SPEAR, false, "A pole with a brass hook for fending a boat off a quay. The quay is a long way off. It fends well.",
			List.of(Kit.click("Fend Off", 50, 8, "You leap forward. Where you land the ground, four blocks wide, takes 250 and everything in it is slowed hard for two seconds.", player -> {
				Acts.leap(player, 1.3, 0.35);
				Tasks.later(14, () -> {
					if (player.isAlive() && !player.isRemoved()) {
						act.blast(player, player.position(), 0xB8A070, 4, 6, 250, hit -> hit.forEach(each -> {
							if (!Gear.resistsControl(each)) {
								Gear.slow(each, 80, 40);
							}
						}));
					}
				});
				Acts.sound(player, "item.trident.throw", 1.2, 0.6);
			})), DAMAGE, 180, STRENGTH, 85, SPEED, 10);
		kit.gear("voyage_signal_lamp", "Signal Lamp", ItemKind.STAFF, false, "A lamp with a shutter for talking to a ship you cannot reach. It talks in long flashes and short ones and means well.",
			List.of(Kit.click("Flash", 70, 12, "A cone of light runs ten blocks. Everything in it is cut for twice your hit and blinded for two seconds.", player -> {
				Acts.sweep(player, CREAM, 10, 50, 2.0, 0.6).forEach(each -> Acts.effect(each, MobEffects.BLINDNESS, 2, 0));
				Acts.sound(player, "block.amethyst_block.chime", 1.4, 1.6);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "voyage_chipping_pick", "Chipping Pick", "The hammer that knocks the scale off a hull. The scale grows back at night.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "voyage_deck_axe", "Deck Axe", "It lived in a glass case on the promenade under the words Break Glass. The glass is still there and so is the axe.", null, HEALTH, 15);
		kit.tool(ItemKind.SHOVEL, "voyage_coal_shovel", "Coal Shovel", "Wide and black. The handle is worn in two places by two hands that were never the same size.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "voyage_planter_hoe", "Planter Hoe", "For the palms in their tubs in the Palm Court. They have never needed it. They are fond of it.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "voyage_rail_rod", "Rail Rod", "Short and jointed, for fishing off the rail. The line goes down a very long way and comes up with something from a different deck.", null, INTELLIGENCE, 20);

		kit.charm("voyage_ticket", "Boarding Ticket", Items.PAPER, "A card ticket with a number on it and no name. It admits one to the ship and to nothing else.",
			"While you are under a roof you have 90 more Defense.", player -> {
				if (!player.level().canSeeSky(player.blockPosition())) {
					act.buff(player, "voyage_ticket", 1.5, DEFENSE, 90);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("voyage_whistle_cord", "Whistle Cord", Items.STRING, "A braided cord with a brass whistle on it, for calling the bridge. Nobody on the bridge has ever answered and everybody has always heard.",
			"While you can see the sky you have 40 more Speed and 40 more Intelligence.", player -> {
				if (player.level().canSeeSky(player.blockPosition())) {
					act.buff(player, "voyage_whistle", 1.5, SPEED, 40, INTELLIGENCE, 40);
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("voyage_consomme", "Clear Soup", Items.BEETROOT_SOUP, "A cup of clear broth on a saucer. It is a very good soup and it has been exactly this hot for some time.", "Drink",
			"Heals 12% of your health and gives 45 more Defense for 25 seconds.", 40, player -> {
				Acts.heal(player, 0.12);
				act.buff(player, "voyage_consomme", 25, DEFENSE, 45);
			}, "minecraft:bowl", 1, "minecraft:carrot", 1);
		kit.food("voyage_ships_biscuit", "Ship's Biscuit", Items.COOKIE, "Hard and square with holes in it in rows, like a very plain ticket. It keeps. Nothing else on board is allowed to say that.", "Eat",
			"Heals 28% of your health and gives 40 more Speed for 20 seconds.", 25, player -> {
				Acts.heal(player, 0.28);
				act.buff(player, "voyage_ships_biscuit", 20, SPEED, 40);
			}, "minecraft:wheat", 2, "minecraft:sugar", 1);
		kit.odd("voyage_deck_plan", "Deck Plan", Items.FILLED_MAP, "A folded plan of every deck with the cabins numbered. The numbers are in a hand that gets steadier toward the stern.",
			Kit.click("Read the Plan", 20, 20, "Every cabin door within forty blocks is marked for six seconds, green where the lock has been turned and red where it has not. It says how many are open.", player -> {
				ServerLevel level = player.level();
				BlockPos at = player.blockPosition();
				int open = 0, shut = 0;
				for (BlockPos pos : BlockPos.betweenClosed(at.offset(-40, -6, -40), at.offset(40, 6, 40))) {
					BlockState state = level.getBlockState(pos);
					if (!state.is(Blocks.IRON_DOOR) || state.getValue(DoorBlock.HALF) != DoubleBlockHalf.LOWER) {
						continue;
					}
					boolean turned = state.getValue(DoorBlock.OPEN);
					open += turned ? 1 : 0;
					shut += turned ? 0 : 1;
					BlockPos spot = pos.immutable();
					Vec3 mark = Vec3.atCenterOf(spot).add(0, 1.4, 0);
					int colour = turned ? 0x55DD66 : 0xDD5544;
					for (int i = 0; i < 6; i++) {
						Tasks.later(i * 20, () -> level.sendParticles(player, new DustParticleOptions(colour, 2.0f), false, true, mark.x, mark.y, mark.z, 4, 0.15, 0.3, 0.15, 0));
					}
				}
				Txt.actionBar(player, "&7Deck plan. " + open + " cabin doors open and " + shut + " shut within forty blocks.");
				Acts.sound(player, "item.book.page_turn", 1.2, 0.8);
			}));

		keyAndCatch();
		creatures(kit);
		site("voyage_smoking_room", "The Smoking Room", 3, "voyage_steward", "voyage_bandsman", "voyage_steward");
		site("voyage_bandstand", "The Bandstand", 3, "voyage_bandsman", "voyage_steward", "voyage_stoker");
		site("voyage_harbour_light", "The Harbour Light", 3, "voyage_stoker", "voyage_steward", "voyage_bandsman");
		kit.loot("voyage_smoking_room", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("voyage_consomme", 1, 3, 0.6), Loot.drop("voyage_cabin_key", 1, 2, 0.5), Loot.rare("voyage_ticket", 0.02));
		kit.loot("voyage_bandstand", Loot.drop("minecraft:note_block", 1, 2, 0.4), Loot.drop("voyage_ships_biscuit", 1, 3, 0.6), Loot.drop("voyage_cabin_key", 1, 1, 0.4), Loot.rare("voyage_whistle_cord", 0.02));
		kit.loot("voyage_harbour_light", Loot.drop("minecraft:gold_nugget", 3, 9, 0.6), Loot.drop("voyage_consomme", 1, 2, 0.5), Loot.drop("voyage_cabin_key", 1, 2, 0.5));
		kit.loot("voyage_strongroom", Loot.drop("minecraft:gold_ingot", 4, 12, 0.7), Loot.drop("voyage_cabin_key", 2, 4, 0.8), Loot.drop("voyage_consomme", 2, 4, 0.6));
		kit.loot("voyage_trunk_third", Loot.drop("minecraft:paper", 1, 4, 0.8), Loot.drop("voyage_ships_biscuit", 1, 3, 0.7), Loot.drop("voyage_cabin_key", 1, 1, 0.3));
		kit.loot("voyage_trunk_second", Loot.drop("minecraft:gold_nugget", 3, 9, 0.6), Loot.drop("voyage_consomme", 1, 2, 0.5), Loot.drop("voyage_cabin_key", 1, 1, 0.4), Loot.rare("voyage_ticket", 0.04));
		kit.loot("voyage_trunk_first", Loot.drop("minecraft:gold_ingot", 2, 6, 0.8), Loot.drop("voyage_consomme", 1, 3, 0.6), Loot.drop("voyage_cabin_key", 1, 2, 0.5), Loot.rare("voyage_whistle_cord", 0.04));
		kit.loot("voyage_purser_desk", Loot.drop("minecraft:paper", 2, 6, 0.8), Loot.drop("voyage_cabin_key", 1, 2, 0.8), Loot.drop("voyage_ships_biscuit", 1, 2, 0.6));
		kit.loot("voyage_post", Loot.drop("minecraft:paper", 4, 10, 0.9), Loot.drop("voyage_consomme", 1, 3, 0.7), Loot.drop("voyage_cabin_key", 1, 2, 0.7));
	}

	/** The key that opens a cabin, and the fish only this sea gives. They are made nowhere. */
	private void keyAndCatch() {
		CustomItem.of("voyage_cabin_key", "Cabin Key", ItemKind.MATERIAL, Rarity.UNCOMMON).look(com.civilcraft.items.Look.of(Items.IRON_NUGGET).model("flat/voyage_cabin_key"))
			.lore("&7Brass with a numbered fob. It fits one lock on the ship and will find it. Hold it beside a cabin door.", "&8Found in copy B12 and nowhere else.")
			.source(Source.EVENT).sell(Math.max(5, Math.round(300 * Math.pow(60, depth())))).register();
		String[][] fish = {
			{"voyage_bilge_eel", "Bilge Eel", "Long and black, pulled up from the dark under the third class decks. It tastes of coal and is not unfriendly."},
			{"voyage_saloon_bream", "Saloon Bream", "A broad silver fish with a pattern on its flanks like a tablecloth. It rises under the middle decks, where the lights are."},
			{"voyage_gilt_herring", "Gilt Herring", "Small and gold. It is caught off the promenade in the early watches and is gone before the middle one."},
			{"voyage_moon_cod", "Moon Cod", "A pale fat cod that only bites after the middle watch. The moon is always on its side."}};
		List<String> ids = new ArrayList<>(List.of("voyage_cabin_key"));
		for (String[] one : fish) {
			CustomItem.of(one[0], one[1], ItemKind.MATERIAL, Rarity.RARE).look(com.civilcraft.items.Look.of(Items.COD).model("flat/" + one[0])).lore("&7" + one[2], "&8Caught in copy B12 and nowhere else.")
				.source(Source.EVENT).sell(Math.max(5, Math.round(120 * Math.pow(60, depth())))).register();
			ids.add(one[0]);
		}
		ItemTags.file("Copy " + label + " | " + name + ", the keys and the catch", ids.toArray(String[]::new));
	}

	private void creatures(Kit kit) {
		steward = kit.creature(MobType.define("voyage_steward", EntityTypes.ZOMBIE).name("Steward").hp(22).speed(0.85).drops(Loot.of(Loot.drop("voyage_cabin_key", 1, 1, 0.35))).every(110, mob -> {
			// It brings the tray down on whoever it is looking at. The pale circle is where.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 12 && player.distanceToSqr(mob) < 400) {
				Vec3 at = player.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 2.6, 28, CREAM).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 2.6) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.06).knockback(0.2));
					}
					Acts.sound((ServerLevel) mob.level(), at, "entity.item.break", 1.2, 0.8);
				});
				Acts.sound(mob, "block.amethyst_block.chime", 1.0, 1.6);
			}
		}), Look.suit("voyage_steward").withHead());
		stoker = kit.creature(MobType.define("voyage_stoker", EntityTypes.HUSK).name("Stoker").hp(34).speed(0.8).scale(1.2).drops(Loot.of(Loot.drop("voyage_cabin_key", 1, 1, 0.25))).every(130, mob -> {
			// It swings a shovel of coals in a line. Step off the line.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 81) {
				Vec3 from = mob.position(), to = player.position().subtract(from).multiply(1, 0, 1).normalize().scale(7).add(from);
				Telegraph.line((ServerLevel) mob.level(), from, to, 1.6, 30, 0xFF7A2A).onFire(() -> {
					if (player.isAlive() && near(from, to, player.position()) <= 1.3) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.09).knockback(0.6));
						player.setRemainingFireTicks(60);
					}
				});
				Acts.sound(mob, "item.firecharge.use", 1.0, 0.7);
			}
		}), Look.suit("voyage_stoker").withHead());
		bandsman = kit.creature(MobType.define("voyage_bandsman", EntityTypes.VINDICATOR).name("Bandsman").hp(26).speed(0.9).every(150, mob -> {
			// It plays one long note and a gold ring spreads out from it. Stand inside the ring or well outside it.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 196) {
				Vec3 at = mob.position();
				Telegraph.ring((ServerLevel) mob.level(), at, 3, 8, 34, GOLD).onFire(() -> {
					double far = player.position().distanceTo(at);
					if (player.isAlive() && far >= 3 && far <= 8) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.07).knockback(0.5));
					}
				});
				Acts.sound(mob, "block.note_block.bell", 1.6, 0.7);
			}
		}), Look.suit("voyage_bandsman").withHead());
		MobType officer = kit.creature(MobType.define("voyage_master_at_arms", EntityTypes.VINDICATOR).name("Master at Arms").hp(46).speed(1.0).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:stick").every(70, mob -> {
				// It blows a whistle, marks a lane and comes down it. Step off the lane.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 25 && player.distanceToSqr(mob) < 400) {
					Vec3 from = mob.position(), to = player.position();
					Telegraph.line((ServerLevel) mob.level(), from, to, 2.0, 30, 0xDDDDEE).onFire(() -> {
						Vec3 way = to.subtract(from).multiply(1, 0, 1).normalize();
						mob.setDeltaMovement(way.x * 1.4, 0.2, way.z * 1.4);
						mob.needsSync = true;
						if (player.isAlive() && near(from, to, player.position()) <= 1.8) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.1).knockback(0.9));
						}
					});
					Acts.sound(mob, "entity.parrot.imitate.pillager", 1.2, 1.4);
				}
			}), Look.suit("voyage_master_at_arms").withHead());
		local(steward, 6);
		local(stoker, 4);
		local(bandsman, 3);
		hunter(officer);
		body = kit.creature(CopyBoss.body("voyage_purser", "The Purser", EntityTypes.ZOMBIE, 2.4), null);
	}

	/** How far a point is from the line between two others. */
	private static double near(Vec3 a, Vec3 b, Vec3 p) {
		Vec3 ab = b.subtract(a);
		double len = ab.lengthSqr();
		double t = len < 1.0E-6 ? 0 : Math.clamp(p.subtract(a).dot(ab) / len, 0, 1);
		return a.add(ab.scale(t)).distanceTo(p);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new ThePurser(this, level, centre, participants);
	}

	/**
	 * The Purser: a thin figure in a white jacket with gold buttons, who holds every key on the ship on one great ring and wants every
	 * passenger in the right cabin. It shuts doors in lines ahead of you, calls out a class and strikes the other two, throws the ring
	 * out and draws it back and rings the gong round itself. After the ring is back it stands at its counter counting and takes a great
	 * deal. In the second half every cabin is overbooked and the floor is struck in three long lanes.
	 */
	private static final class ThePurser extends CopyBoss {
		private long holdUntil;

		ThePurser(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("voyage_ticket", 0.06), rare("voyage_whistle_cord", 0.06));
			basicAttack(pct(8), 1.8);
			move(shuttingDoors(), 1.6, 10);
			move(wrongClass(), 1.8, 12);
			move(masterKey(), 1.6, 14);
			move(circles("Dinner Gong", GOLD, 3.2, 12, null, target -> {
				List<Vec3> spots = new ArrayList<>(round(boss().position(), 7, 8.5, boss().getRandom().nextDouble() * 6));
				spots.add(boss().position());
				return spots;
			}), 1.4, 9);
			move(overbooked().fromPhase(2), 1.8, 16);
			phase(0.5, () -> {
				say("&fThe tables are laid. Stewards, please.");
				call(steward, 3, 10);
			});
			phase(0.25, () -> {
				say("&fEvery stoker is wanted on deck.");
				call(stoker, 2, 10);
			});
		}

		@Override
		protected double damageTakenScale() {
			return level().getGameTime() < holdUntil ? 1.7 : 0.55;
		}

		/** Three rows of doors shut across the way between it and you, each with a gap left open somewhere. */
		private Move shuttingDoors() {
			return Move.of("Shutting Doors", (fight, target, windup) -> {
				Vec3 mid = boss().position(), way = target.position().subtract(mid).multiply(1, 0, 1);
				way = way.lengthSqr() < 1.0E-4 ? new Vec3(1, 0, 0) : way.normalize();
				Vec3 side = new Vec3(-way.z, 0, way.x);
				for (int row = 0; row < 3; row++) {
					Vec3 centre = mid.add(way.scale(8 + row * 6.5));
					double gap = (boss().getRandom().nextDouble() - 0.5) * 12;
					for (int end = -1; end <= 1; end += 2) {
						Vec3 from = centre.add(side.scale(gap + end * 2.2)), to = centre.add(side.scale(end * 15.0));
						Telegraph mark = Telegraph.line(level(), from, to, 2.4, (int) windup + row * 14, 0xB8A070);
						fight.mark(mark, () -> {
							fight.hit(mark, pct(13), 0.8, mid);
							Acts.sound(boss(), "block.iron_door.close", 2, 0.7);
						});
					}
				}
				Acts.sound(boss(), "block.iron_door.close", 3, 0.5);
			});
		}

		/** It calls out a class. The floor is drawn in three bands and the two that are not yours are struck. */
		private Move wrongClass() {
			return Move.of("Wrong Class", (fight, target, windup) -> {
				Vec3 mid = boss().position();
				double turn = boss().getRandom().nextDouble() * Math.PI;
				Vec3 along = new Vec3(Math.cos(turn), 0, Math.sin(turn)), across = new Vec3(-along.z, 0, along.x);
				int safe = boss().getRandom().nextInt(3);
				say("&fYour ticket is for &6" + new String[] {"Third Class", "Second Class", "First Class"}[safe] + "&f. Please stand in your class.");
				for (int i = 0; i < 3; i++) {
					if (i == safe) {
						continue;
					}
					Vec3 centre = mid.add(across.scale((i - 1) * 13.0));
					Telegraph mark = Telegraph.line(level(), centre.add(along.scale(-26)), centre.add(along.scale(26)), 12.0, (int) windup, 0xA83C3C);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(18), 1.0, centre);
						Sfx.line(level(), centre.add(along.scale(-26)).add(0, 0.6, 0), centre.add(along.scale(26)).add(0, 0.6, 0), ParticleTypes.CRIT, 1.2);
					});
				}
				Acts.sound(boss(), "block.bell.use", 3, 0.6);
			});
		}

		/** The ring is thrown out along one lane and drawn back along another, and then it stands at its counter and counts. */
		private Move masterKey() {
			return Move.of("Master Key", (fight, target, windup) -> {
				Vec3 mid = boss().position(), to = target.position().subtract(mid).multiply(1, 0, 1);
				to = to.lengthSqr() < 1.0E-4 ? new Vec3(1, 0, 0) : to.normalize().scale(Math.min(26, Math.max(10, target.position().distanceTo(mid))));
				Vec3 end = mid.add(to), side = new Vec3(-to.z, 0, to.x).normalize().scale(5.5);
				Telegraph out = Telegraph.line(level(), mid, end, 3.2, (int) windup, GOLD);
				fight.mark(out, () -> {
					fight.hit(out, pct(15), 1.2, mid);
					Sfx.line(level(), mid.add(0, 0.8, 0), end.add(0, 0.8, 0), ParticleTypes.CRIT, 1.0);
				});
				Telegraph back = Telegraph.line(level(), end.add(side), mid.add(side), 3.2, (int) windup + 22, GOLD);
				fight.mark(back, () -> {
					fight.hit(back, pct(15), 1.2, end);
					Sfx.line(level(), end.add(side).add(0, 0.8, 0), mid.add(side).add(0, 0.8, 0), ParticleTypes.CRIT, 1.0);
				});
				holdUntil = level().getGameTime() + (long) windup + 22 + 20 * 4;
				Acts.sound(boss(), "block.chain.place", 3, 0.6);
			});
		}

		/** Every cabin is overbooked: three long lanes cut across the whole floor one after another. */
		private Move overbooked() {
			return Move.of("Overbooked", (fight, target, windup) -> {
				Vec3 mid = boss().position();
				double turn = boss().getRandom().nextDouble() * Math.PI;
				Vec3 along = new Vec3(Math.cos(turn), 0, Math.sin(turn)), across = new Vec3(-along.z, 0, along.x);
				say("&fThe ship is full. Please make room.");
				for (int i = 0; i < 3; i++) {
					Vec3 centre = mid.add(across.scale((i - 1) * 15.0));
					Telegraph mark = Telegraph.line(level(), centre.add(along.scale(-28)), centre.add(along.scale(28)), 8.0, (int) windup + i * 18, 0xD8D0B8);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(17), 1.0, centre);
						Acts.sound(boss(), "block.iron_door.open", 2, 0.5);
					});
				}
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState white = Blk.of("white_concrete"), black = Blk.of("black_concrete"), gold = Blk.of("gold_block"), skin = Blk.of("smooth_sandstone"),
				iron = Blk.of("iron_block"), cap = Blk.of("blue_concrete");
			Body purser = Body.on(boss())
				.block(black, -1.3, 4.5, 0, 2.2f, 9f, 2.4f).block(black, 1.3, 4.5, 0, 2.2f, 9f, 2.4f)
				.block(white, 0, 14.0, 0, 6.6f, 10f, 3.8f).block(white, 0, 9.4, 1.9, 6.0f, 4.4f, 0.8f).block(white, 0, 9.4, -1.9, 6.0f, 4.4f, 0.4f)
				.block(white, -4.5, 14.2, 0, 2.2f, 9.2f, 2.4f).block(white, 4.5, 14.2, 0, 2.2f, 9.2f, 2.4f)
				.block(skin, -4.5, 9.0, 0, 1.8f, 1.6f, 1.8f).block(skin, 4.5, 9.0, 0, 1.8f, 1.6f, 1.8f)
				.block(gold, -0.9, 16.4, -2.0, 0.7f, 0.7f, 0.3f).block(gold, -0.9, 14.6, -2.0, 0.7f, 0.7f, 0.3f).block(gold, -0.9, 12.8, -2.0, 0.7f, 0.7f, 0.3f)
				.block(gold, 0.9, 16.4, -2.0, 0.7f, 0.7f, 0.3f).block(gold, 0.9, 14.6, -2.0, 0.7f, 0.7f, 0.3f).block(gold, 0.9, 12.8, -2.0, 0.7f, 0.7f, 0.3f)
				.block(gold, -3.9, 19.2, 0, 2.6f, 0.7f, 2.8f).block(gold, 3.9, 19.2, 0, 2.6f, 0.7f, 2.8f)
				.block(skin, 0, 21.6, 0, 3.4f, 3.8f, 3.4f).block(cap, 0, 24.0, 0, 4.2f, 1.2f, 4.2f).block(gold, 0, 23.2, 0, 4.4f, 0.5f, 4.4f).block(black, 0, 23.4, -2.8, 3.6f, 0.4f, 1.6f);
			for (int i = 0; i < 12; i++) {
				double a = Math.PI * 2 * i / 12;
				purser.block(gold, -7.6 + Math.cos(a) * 3.4, 13.0 + Math.sin(a) * 3.4, -0.4, 1.1f, 1.1f, 1.1f);
			}
			for (int i = 0; i < 5; i++) {
				purser.block(iron, -10.4 + i * 1.4, 8.6 - (i % 2) * 0.8, -0.4, 0.6f, 2.6f, 0.5f).block(gold, -10.4 + i * 1.4, 10.2 - (i % 2) * 0.8, -0.4, 1.0f, 1.0f, 0.6f);
			}
			purser.start();
			onCleanup(purser::stop);
		}
	}
}
