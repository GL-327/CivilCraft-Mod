package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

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
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyBoss;
import com.civilcraft.world.copies.Kit;
import com.civilcraft.world.copies.Letter;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Dresser;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import com.civilcraft.world.copies.piece.GreatLibrary;
import com.civilcraft.world.copies.piece.LibraryTown;
import com.civilcraft.world.copies.piece.SetPiece;
import com.civilcraft.world.structure.SiteLoot;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.Filterable;
import net.minecraft.world.Container;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.item.component.ItemLore;
import net.minecraft.world.item.component.WrittenBookContent;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LecternBlock;
import net.minecraft.world.level.block.entity.LecternBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Copy D11, The Library. Subject: one catalogue scroll from the bench in C-11, every plant listed with where it came from, shelved. A
 * harbour town of white stone on a flat coast with the sea to the east, and in it the hall: 2,000 long, open to the sky down the
 * middle, with walls of pigeonholes 200 high. The one thing only this copy does is the reading. Every scroll on a reading desk lists
 * other scrolls and where they are shelved. Take one to the post and the post reads it and marks the scrolls it names. Fetch those
 * and they name more, and every chain ends at a cache. The Shelver puts back what is left lying and takes back what is carried too far.
 */
public final class Library extends Copy {
	private static final String[] PARTS = {"white_harbour", "physic_garden", "papyrus_delta", "salt_shore"};
	private static final int CREAM = 0xF0DFA8;
	private static final int INK = 0x2E3A5C;
	private static final int HONEY = 0xE8B04A;
	private static final int BASE = 64;
	private static final int SEA = 62;
	private static final int REACHES = GreatLibrary.REACHES;
	/** The white road to the front door: how far it runs from the middle of the hall and how far along it people arrive. */
	private static final int ROAD = 330;
	private static final int ARRIVAL = 205;
	private static final String[] REACH_NAMES = {"Salt Light", "Small Lamps", "the Ink Well", "Quiet Stairs", "the Copyists", "Fern Court", "Honey Floor", "Long Tables", "the Maps",
		"the Sundial", "Bale Row", "Returns", "Cistern Court", "Lantern Row", "the Index", "Narrow Doors", "Lost Property", "Blue Tiles", "Last Light", "the Bookend"};
	/** The chains of reading: six, each three to five desks long, found from the seed. */
	private static long worldSeed;
	private static SetPiece hall;
	private static final Map<UUID, Long> TAKEN = new HashMap<>();
	private static final Map<UUID, Long> TOLD = new HashMap<>();
	private static final Map<UUID, Long> READ = new HashMap<>();
	private static final Map<UUID, Integer> STAMPS = new HashMap<>();
	private static Acts acts;
	private static MobType copyist;
	private static MobType runner;
	private static MobType body;

	public Library() {
		super(Letter.D, 11, "The Library", 0xE8C878);
	}

	@Override
	public String subject() {
		return "one catalogue scroll from the bench in C-11, every plant listed with where it came from, shelved";
	}

	@Override
	public String arrival() {
		return "Reading: dry. Paper, lamp oil and a long way off a scroll unrolling.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:library_ashlar", "cc:library_papyrus");
	}

	/** In the road between the cypresses, with the front of the hall ahead. */
	@Override
	public BlockPos arrivalHint() {
		SetPiece h = hall;
		return h == null ? null : new BlockPos(h.x, 0, h.z + ARRIVAL);
	}

	/** The reading rooms, the quay and the town. */
	@Override
	public List<Stand> stands() {
		SetPiece h = hall;
		return h == null ? List.of() : LibraryTown.stands(h.x, h.z, worldSeed);
	}

	@Override
	public String bossPlace() {
		return "library_stacks_room";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Harbour(seed);
	}

	// the reading

	/** The desk the n-th step of chain c stands at. Chains never share a desk. */
	static int desk(long seed, int chain, int step) {
		return Math.floorMod((int) (seed * 31 + chain * 7 + 3) + chain * 3 + step * 6, REACHES);
	}

	/** Which chain a desk is on and at which step, or null. */
	static int[] chainOf(long seed, int desk) {
		for (int c = 0; c < 4; c++) {
			for (int s = 0; s < 5; s++) {
				if (desk(seed, c, s) == desk) {
					return new int[] {c, s};
				}
			}
		}
		return null;
	}

	/** The desk a scroll names after its own, or -1 at the end of a chain. */
	static int next(long seed, int desk) {
		int[] at = chainOf(seed, desk);
		if (at == null || at[1] >= 3 + at[0] % 2) {
			return -1;
		}
		return desk(seed, at[0], at[1] + 1);
	}

	private static BlockPos deskAt(int r) {
		BlockPos z = hall == null ? null : hall.zone("desk_" + r);
		return z;
	}

	/**
	 * Once a second for each person. The desks are dressed with their scrolls, a sneak beside one lifts it, a sneak beside the post
	 * reads what is carried and marks the next desks, the Shelver puts back what is left lying and a few small things go wrong.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		SetPiece h = hall;
		if (h == null || !h.outer().grow(40).covers((int) player.getX(), (int) player.getZ())) {
			return;
		}
		long now = level.getGameTime();
		BlockPos post = h.zone("post");
		for (int r = 0; r < REACHES; r++) {
			BlockPos at = deskAt(r);
			if (at == null || !near(player, at, 14)) {
				continue;
			}
			dressDesk(level, at, r);
			if (near(player, at, 3) && player.isShiftKeyDown() && player.getMainHandItem().isEmpty()) {
				take(player, level, r, now);
			}
		}
		if (post != null && near(player, post, 14)) {
			dressPost(level, post);
			if (near(player, post, 3) && player.isShiftKeyDown()) {
				read(player, level, now);
			}
		}
		BlockPos subject = h.zone("subject");
		if (subject != null && near(player, subject, 20)) {
			BlockPos lectern = subject.offset(2, 0, 0);
			if (level.getBlockState(lectern).isAir()) {
				level.setBlock(lectern, Blocks.LECTERN.defaultBlockState().setValue(LecternBlock.FACING, Direction.SOUTH).setValue(LecternBlock.HAS_BOOK, true), Block.UPDATE_ALL);
				bookOn(level, lectern, "Catalogue of Plants", List.of("Fern, from the cold side of the world. Fern, from the warm side. Fern, a kind we have not met and have shelved under F anyway.",
					"Papyrus, from the delta. Papyrus, from the other delta. We have written down which is which and it makes no difference to the paper.",
					"This catalogue lists the plants in the courts of this building. It also lists the catalogue. See the catalogue."));
			}
		}
		shelve(player, level, now);
		dots(player, level);
		wrong(player, level, h);
	}

	private static boolean near(ServerPlayer player, BlockPos at, int range) {
		return Math.abs(player.getX() - at.getX()) < range && Math.abs(player.getZ() - at.getZ()) < range && Math.abs(player.getY() - at.getY()) < 14;
	}

	private static void dressDesk(ServerLevel level, BlockPos stand, int r) {
		BlockPos lectern = stand.offset(0, 0, -1);
		if (level.isLoaded(lectern) && !level.getBlockState(lectern).is(Blocks.LECTERN)) {
			level.setBlock(lectern, Blocks.LECTERN.defaultBlockState().setValue(LecternBlock.FACING, Direction.SOUTH).setValue(LecternBlock.HAS_BOOK, true), Block.UPDATE_ALL);
			int n = next(worldSeed, r);
			String named = n < 0 ? "Nothing further is listed. The last line says: see under the floor of this reach." : "Listed here: the desk in " + REACH_NAMES[n] + ". A second line says the desk in "
				+ REACH_NAMES[Math.floorMod(r * 7 + 3, REACHES)] + ", crossed out.";
			bookOn(level, lectern, "Scroll of " + REACH_NAMES[r], List.of("This scroll lists other scrolls and says where each is shelved.", named,
				"It does not list itself. Somebody has pencilled that in."));
		}
	}

	private static void bookOn(ServerLevel level, BlockPos lectern, String title, List<String> pages) {
		if (level.getBlockEntity(lectern) instanceof LecternBlockEntity block) {
			List<Filterable<Component>> text = pages.stream().map(page -> Filterable.passThrough((Component) Component.literal(page))).toList();
			ItemStack stack = new ItemStack(Items.WRITTEN_BOOK);
			stack.set(DataComponents.WRITTEN_BOOK_CONTENT, new WrittenBookContent(Filterable.passThrough(title), "unsigned", 0, text, true));
			block.setBook(stack);
		}
	}

	private static int scrollsHeld(ServerPlayer player) {
		int n = 0;
		for (ItemStack stack : player.getInventory().getNonEquipmentItems()) {
			if (scrollSite(stack) >= 0) {
				n += stack.getCount();
			}
		}
		return n;
	}

	static int scrollSite(ItemStack stack) {
		if (!stack.is(Items.PAPER)) {
			return -1;
		}
		CustomData data = stack.get(DataComponents.CUSTOM_DATA);
		return data == null ? -1 : data.copyTag().getIntOr("library_desk", -1);
	}

	private void take(ServerPlayer player, ServerLevel level, int r, long now) {
		Long last = TAKEN.get(player.getUUID());
		if (last != null && now - last < 60) {
			return;
		}
		TAKEN.put(player.getUUID(), now);
		if (scrollsHeld(player) >= 4) {
			Txt.actionBar(player, "&7A hand takes the scroll back off the desk. Four is the most it likes to see carried.");
			Acts.sound(player, "item.book.page_turn", 1.2, 0.6);
			return;
		}
		ItemStack scroll = new ItemStack(Items.PAPER);
		scroll.set(DataComponents.CUSTOM_NAME, Component.literal("Scroll of " + REACH_NAMES[r]));
		scroll.set(DataComponents.LORE, new ItemLore(List.of(Component.literal("Shelved in " + REACH_NAMES[r] + "."), Component.literal("Take it to the post to have it read."))));
		CustomData.update(DataComponents.CUSTOM_DATA, scroll, tag -> {
			tag.putInt("library_desk", r);
			tag.putLong("library_born", now);
		});
		if (!player.getInventory().add(scroll)) {
			level.addFreshEntity(new ItemEntity(level, player.getX(), player.getY() + 0.5, player.getZ(), scroll));
		}
		Acts.sound(player, "item.book.page_turn", 1.4, 1.0);
		Txt.actionBar(player, "&fYou lift the scroll of " + REACH_NAMES[r] + ". Carry it to the post.");
	}

	private void dressPost(ServerLevel level, BlockPos post) {
		BlockPos lectern = post.offset(0, 0, -1);
		if (!level.getBlockState(lectern).is(Blocks.LECTERN)) {
			level.setBlock(lectern, Blocks.LECTERN.defaultBlockState().setValue(LecternBlock.FACING, Direction.SOUTH).setValue(LecternBlock.HAS_BOOK, true), Block.UPDATE_ALL);
			bookOn(level, lectern, "The Catalogue", List.of("We came to read. Every scroll is a list of other scrolls. We began a catalogue of them.",
				"The catalogue grew. We began a catalogue of the catalogue so that we could find the first one.",
				"Bring a scroll to this desk and sneak. The desk will read it and say where the next ones are shelved.",
				"The last entry is the catalogue. It lists itself. We have stopped checking."));
		}
	}

	/** Sneaking at the post with scrolls in the pack: the first is read, its desk is marked and the one it names is marked too. */
	private void read(ServerPlayer player, ServerLevel level, long now) {
		Long last = READ.get(player.getUUID());
		if (last != null && now - last < 80) {
			return;
		}
		for (ItemStack stack : player.getInventory().getNonEquipmentItems()) {
			int site = scrollSite(stack);
			if (site < 0) {
				continue;
			}
			READ.put(player.getUUID(), now);
			stack.shrink(1);
			int n = next(worldSeed, site);
			if (n < 0) {
				player.addTag("library_reward_" + site);
				Txt.actionBar(player, "&aThe post reads it to the end. Under the floor of " + REACH_NAMES[site] + " there is a cache. It is marked.");
			} else {
				player.addTag("library_mark_" + n);
				Txt.actionBar(player, "&aThe post reads it. It names the desk in " + REACH_NAMES[n] + ". That desk is marked.");
			}
			Acts.sound(player, "item.book.page_turn", 1.4, 0.8);
			return;
		}
		Long told = TOLD.get(player.getUUID());
		if (told == null || now - told > 600) {
			TOLD.put(player.getUUID(), now);
			Txt.actionBar(player, "&7The desk waits. Bring it a scroll from a desk in the hall.");
		}
	}

	/** A cache under the floor of a reading's last desk, made the first time somebody who read it comes near. */
	private void cache(ServerPlayer player, ServerLevel level, int r) {
		BlockPos stand = deskAt(r);
		if (stand == null || !near(player, stand, 10) || !player.entityTags().contains("library_reward_" + r)) {
			return;
		}
		BlockPos chest = stand.offset(2, 0, 0);
		if (!level.getBlockState(chest).is(Blocks.CHEST)) {
			level.setBlock(chest, Blocks.CHEST.defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.SOUTH), Block.UPDATE_ALL);
			if (level.getBlockEntity(chest) instanceof Container container) {
				SiteLoot.fill(container, "library_cache", "library_cache", level.getRandom());
			}
			if (r % 2 == 0) {
				for (int i = 0; i < 4; i++) {
					level.setBlock(chest.offset(1 + i % 2, 0, i / 2), Blk.of("cc:library_ashless_gold_ore"), Block.UPDATE_ALL);
				}
			}
			Sfx.burst(level, Vec3.atCenterOf(chest).add(0, 1, 0), ParticleTypes.END_ROD, 30, 0.6);
			Acts.sound(level, Vec3.atCenterOf(chest), "block.chest.open", 1.2, 0.8);
		}
	}

	/** The Shelver puts back whatever is left lying and takes back a scroll that has been carried for twelve minutes. */
	private void shelve(ServerPlayer player, ServerLevel level, long now) {
		for (int r = 0; r < REACHES; r++) {
			cache(player, level, r);
		}
		for (ItemEntity item : level.getEntitiesOfClass(ItemEntity.class, new AABB(player.blockPosition()).inflate(30))) {
			if (scrollSite(item.getItem()) >= 0 && item.getAge() > 200) {
				Sfx.burst(level, item.position(), ParticleTypes.POOF, 6, 0.1);
				item.discard();
				Txt.actionBar(player, "&7Something has put a scroll back. You did not see it do it.");
			}
		}
		for (ItemStack stack : player.getInventory().getNonEquipmentItems()) {
			if (scrollSite(stack) >= 0) {
				CustomData data = stack.get(DataComponents.CUSTOM_DATA);
				if (data != null && now - data.copyTag().getLongOr("library_born", now) > 14400) {
					stack.setCount(0);
					Txt.actionBar(player, "&7A scroll in your pack has gone back to its desk. It was overdue.");
				}
			}
		}
	}

	/** The desks that have been named to somebody are shown as a line of dust toward the nearest. */
	private void dots(ServerPlayer player, ServerLevel level) {
		BlockPos best = null;
		double far = 1.0E9;
		for (int r = 0; r < REACHES; r++) {
			BlockPos at = deskAt(r);
			if (at != null && player.entityTags().contains("library_mark_" + r) && player.distanceToSqr(at.getX(), at.getY(), at.getZ()) < far && scrollsHeld(player) == 0) {
				far = player.distanceToSqr(at.getX(), at.getY(), at.getZ());
				best = at;
			}
		}
		if (best == null || far < 36) {
			return;
		}
		Vec3 here = player.position();
		double dx = best.getX() + 0.5 - here.x, dz = best.getZ() + 0.5 - here.z, d = Math.hypot(dx, dz);
		for (int i = 3; i < 20; i++) {
			double x = here.x + dx / d * i * 2, z = here.z + dz / d * i * 2;
			level.sendParticles(player, new DustParticleOptions(INK, 1.4f), false, true, x, here.y + 0.3, z, 1, 0, 0, 0, 0);
		}
	}

	/** Small wrong things: every lamp goes out at once and comes back, a scroll unrolls a long way off, and a label has the reader's name on it. */
	private void wrong(ServerPlayer player, ServerLevel level, SetPiece h) {
		int roll = level.getRandom().nextInt(700);
		Vec3 here = player.position();
		if (roll < 2) {
			Acts.sound(level, here, "block.fire.extinguish", 1.4, 0.7);
			Acts.effect(player, MobEffects.DARKNESS, 4, 0);
			Txt.actionBar(player, "&7A smell of smoke, and every lamp goes out. When they come back nothing is burnt.");
		} else if (roll < 5) {
			Acts.sound(level, here.add(level.getRandom().nextInt(60) - 30, 4, level.getRandom().nextInt(60) - 30), "item.book.page_turn", 1.6, 0.5);
			Txt.actionBar(player, "&7Far off a scroll is unrolling by itself. It goes on for a long time.");
		} else if (roll < 7) {
			Txt.actionBar(player, "&7The label on a scroll says " + player.getName().getString() + ", filed under tomorrow.");
		}
	}

	// the land

	/**
	 * The coast. White harbour round the hall, physic gardens in cells, a papyrus delta of pools and cane, and the sea to the east of the hall
	 * with a salt shore along it. The ground is level for a long way round the hall and comes back to the land's own over 64.
	 */
	private static final class Harbour extends Land {
		/** How wide the sea in front of the quay is. */
		private static final int STRAIT = 900;
		private final BlockState bed = b("bedrock"), ashlar = b("cc:library_ashlar"), bale = b("cc:library_papyrus"), water = b("water"), grass = b("grass_block"),
			dirt = b("dirt"), sand = b("sand"), tuft = b("short_grass"), fern = b("fern"), cane = b("sugar_cane[age=0]"), azaleaLog = b("oak_log[axis=y]"),
			azaleaLeaves = b("flowering_azalea_leaves[persistent=true]"), cypressLog = b("spruce_log[axis=y]"), cypress = b("spruce_leaves[persistent=true]"), post = b("birch_fence"),
			lantern = b("lantern"), moss = b("moss_block"), clay = b("clay"), smooth = b("smooth_sandstone"), tile = b("smooth_quartz"), kerb = b("chiseled_sandstone"),
			cut = b("cut_sandstone"), bollard = b("andesite_wall[up=true]");
		private final SetPiece piece;

		Harbour(long seed) {
			super(seed);
			piece = GreatLibrary.hall(seed, BASE, new GreatLibrary.Palette(ashlar, b("cc:library_pigeonhole"), b("cc:library_scrolls"), b("bookshelf"), bale, b("smooth_quartz")));
			hall = piece;
			worldSeed = seed;
		}

		@Override
		public int seaLevel() {
			return SEA + 1;
		}

		@Override
		public List<SetPiece> pieces() {
			return List.of(piece);
		}

		/** How much of the ground at a spot belongs to the road to the front door, from 1 on it to 0 well off it. */
		private double road(int x, int z) {
			double off = Math.max(Math.abs(x - piece.x) - 14, Math.max(60 - (z - piece.z), z - piece.z - ROAD));
			return Noise.step(24, 0, off);
		}

		/**
		 * How far out to sea a spot is, below nought on land. The sea lies east of the hall and all along the quay on its north side, where
		 * it is {@link #STRAIT} wide.
		 */
		private double shore(int x, int z) {
			double wild = Noise.step(LibraryTown.QUAY_HALF, LibraryTown.QUAY_HALF + 220, Math.abs(x - piece.x)), out = piece.z + LibraryTown.QUAY_EDGE - z;
			double east = x - (piece.x + 1180 + 60 * Noise.at(seed ^ 21, x, z, 300));
			double north = Math.min(out + wild * 90 * Noise.at(seed ^ 22, x, z, 260), STRAIT - out + 120 * Noise.at(seed ^ 24, x, z, 320));
			return Math.max(east, north);
		}

		private boolean quay(int x, int z) {
			return LibraryTown.quay(x - piece.x, z - piece.z);
		}

		private boolean town(int x, int z) {
			return LibraryTown.town(x - piece.x, z - piece.z);
		}

		private int kind(int x, int z) {
			if (quay(x, z) || town(x, z)) {
				return 0;
			}
			if (shore(x, z) > -90) {
				return 3;
			}
			if (Math.hypot(x - piece.x, z - piece.z) < 1500 && Math.abs(z - piece.z) < 200 || road(x, z) > 0.5) {
				return 0;
			}
			return (int) (Noise.cell(seed ^ 1, x, z, 280).roll(1) * 3);
		}

		private int own(int x, int z) {
			if (quay(x, z) || town(x, z)) {
				return BASE;
			}
			int out = piece.z + LibraryTown.QUAY_EDGE - z;
			if (Math.abs(x - piece.x) <= LibraryTown.QUAY_HALF && out > 0 && out < 200) {
				// The wall of the quay goes straight down, deep enough for a ship, and the bottom falls away further out.
				return SEA - 14 - (int) Math.round(8 * Noise.step(0, 120, out) + (1 - Noise.step(120, 190, out)) * 2 * Noise.at(seed ^ 23, x, z, 40));
			}
			double h = BASE + 0.5 + 1.2 * Noise.layers(seed ^ 7, x, z, 140, 3);
			if (kind(x, z) == 1) {
				h += 2 * Noise.step(0, 1, Noise.at(seed ^ 8, x, z, 50));
			}
			double sea = Noise.step(-40, 30, shore(x, z));
			h = Noise.mix(h, SEA - 22, sea);
			if (kind(x, z) == 2 && shore(x, z) < -150) {
				double pool = 1 - Noise.step(0.55, 0.75, Noise.at(seed ^ 5, x, z, 55));
				h = Noise.mix(h, SEA - 3, pool);
			}
			return (int) Math.round(Noise.mix(h, BASE, road(x, z)));
		}

		@Override
		public int surface(int x, int z) {
			return piece.surface(x, z, own(x, z));
		}

		@Override
		public int biome(int x, int z) {
			return kind(x, z);
		}

		@Override
		public void column(Column c) {
			int top = own(c.x, c.z), kind = kind(c.x, c.z);
			c.set(c.minY, bed);
			c.fill(c.minY + 1, top - 14, ashlar);
			c.fill(top - 13, top - 6, bale);
			c.fill(top - 5, top - 1, kind == 3 ? sand : dirt);
			boolean wet = top < SEA;
			c.set(top, wet ? clay : kind == 3 ? sand : kind == 0 ? smooth : kind == 1 ? grass : moss);
			if (wet) {
				c.fill(top + 1, SEA, water);
			}
			paving(c, top);
			avenue(c, top);
		}

		/** The flags of the quay and of the streets, with a lamp at every corner. */
		private void paving(Column c, int top) {
			int ix = c.x - piece.x, iz = c.z - piece.z;
			if (LibraryTown.quay(ix, iz)) {
				int out = iz - LibraryTown.QUAY_EDGE;
				c.set(top, out == 0 ? kerb : out == 6 || Math.floorMod(ix, 12) == 0 && out < 28 ? tile : (Math.floorDiv(ix, 3) + Math.floorDiv(iz, 3)) % 2 == 0 ? smooth : cut);
				c.fill(top - 16, top - 1, ashlar);
				if (out == 1 && Math.floorMod(ix, 40) == 20) {
					c.set(top + 1, bollard);
				} else if (out == 7 && Math.floorMod(ix, 40) == 0) {
					c.fill(top + 1, top + 3, post);
					c.set(top + 4, lantern);
				}
			} else if (LibraryTown.town(ix, iz)) {
				c.set(top, (ix + iz) % 7 == 0 ? tile : (Math.floorDiv(ix, 2) + Math.floorDiv(iz, 2)) % 2 == 0 ? smooth : cut);
				int in = Math.floorMod(Math.abs(ix) - LibraryTown.ROAD_SIDE, LibraryTown.PLOT + LibraryTown.STREET), down = Math.floorMod(iz - LibraryTown.TOWN_FROM, LibraryTown.PLOT + LibraryTown.STREET);
				if (Math.abs(ix) > LibraryTown.ROAD_SIDE && in == LibraryTown.PLOT + 1 && down == LibraryTown.PLOT + 1) {
					c.fill(top + 1, top + 3, post);
					c.set(top + 4, lantern);
				}
			}
		}

		/** The road itself, white with a carved kerb, a lamp every 24 blocks and a cypress every 12 on both sides. */
		private void avenue(Column c, int top) {
			int along = c.z - piece.z, side = Math.abs(c.x - piece.x);
			if (along < 60 || along > ROAD || side > 11) {
				return;
			}
			if (side <= 4) {
				c.set(top, side == 4 ? kerb : (Math.floorDiv(c.x - piece.x, 2) + Math.floorDiv(along, 2)) % 2 == 0 ? smooth : tile);
				if (side == 4 && Math.floorMod(along, 24) == 6) {
					c.fill(top + 1, top + 3, post);
					c.set(top + 4, lantern);
				}
				return;
			}
			double r = Math.hypot(side - 9, Math.floorMod(along, 12) - 6);
			// None beside the spot people arrive at, so the doorway there is seen whole.
			if (Math.abs(along - ARRIVAL) < 9) {
				return;
			}
			for (int y = 1; y <= 15; y++) {
				double reach = y < 3 ? 0 : y < 11 ? 1.6 : y < 14 ? 1.1 : 0.4;
				if (r < 0.5 && y < 12) {
					c.set(top + y, cypressLog);
				} else if (r <= reach) {
					c.set(top + y, cypress);
				}
			}
		}

		@Override
		public void dress(Dresser d) {
			d.scatter(1.8, 1, (x, y, z) -> d.patch(x, y, z, 6, 12, tuft));
			d.scatter(1.0, 1, (x, y, z) -> d.patch(x, y, z, 5, 9, fern));
			d.scatter(0.35, 1, (x, y, z) -> d.tree(x, y, z, 3, 2.6, azaleaLog, azaleaLeaves));
			d.scatter(0.25, 0, (x, y, z) -> {
				int height = d.range(9, 14);
				d.post(x, y, z, height, cypressLog);
				d.blob(x, y + height, z, 1.6, 3.2, 1.6, 0.2, true, cypress);
			});
			d.scatter(0.04, 0, (x, y, z) -> {
				d.post(x, y, z, 3, post);
				d.set(x, y + 4, z, lantern);
			});
			d.scatter(2.0, 2, (x, y, z) -> d.post(x, y, z, d.range(2, 4), cane));
			d.scatter(0.6, 2, (x, y, z) -> d.patch(x, y, z, 5, 8, tuft));
			d.scatter(0.3, 3, (x, y, z) -> d.patch(x, y, z, 4, 5, tuft));
		}
	}

	// what is made here

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("library_ashlar", "Library Ashlar", 1.8, 0, "White stone cut so true that the joints cannot be found. Somebody has indexed them anyway.");
		kit.block("library_pigeonhole", "Pigeonhole Frame", 1.0, 0, "Honey wood in a lattice of small square holes. Each hole is exactly large enough for what it holds.");
		kit.block("library_scrolls", "Scroll Bundle", 0.8, 0, "A bundle of rolled paper from the end. Every roll has a label hanging off it on a cord.");
		kit.block("library_papyrus", "Papyrus Bale", 0.9, 0, "Reeds beaten flat and stacked in layers. The ground here is made of it, further down than anyone has read.");
		kit.ore("library_papyrite", "Papyrite", 0, 0, 58, 0, Items.RAW_COPPER, "Pale gold stone with fibres through it like paper. It will not tear, which is a disappointment to scholars.");
		kit.ore("library_shelfiron", "Shelfiron", 1, -30, 52, 0, Items.RAW_IRON, "Iron in flat grey shelves, one over another with a gap between. You can almost slide something in.");
		kit.ore("library_tagsilver", "Tagsilver", 2, -64, 40, 1, Items.RAW_GOLD, "Silver in small tags, each tied to the rock with a thread. A number is stamped on every one.");
		kit.ore("library_ashless_gold", "Ashless Gold", 3, -64, 18, 3, Items.RAW_GOLD, "Gold that has never been near a fire and has never needed to be. It is warm anyway.");
		kit.part("library_index_card", "Index Card", Items.PAPER, "A card with one line on it, which says see the catalogue. The catalogue says see this card.");

		kit.armour("library_reader", "Reader's Plate", new String[] {"Scroll Case Helm", "Pigeonhole Breastplate", "Robe Leggings", "Felt Slippers"}, 0xE8D8A0, 1.0,
				"A breastplate of pigeonholes with a scroll end showing in every hole. A long reading robe in cream and honey falls behind it like a cape. The helmet is a scroll case with its label hanging off the top on a cord like a plume.", HEALTH, 45, DEFENSE, 25)
			.two("Catalogued. +50 Defense and +20 Health.", DEFENSE, 50, HEALTH, 20)
			.four("Quiet: while you stand still you mend 1.5% of your health every second.", INTELLIGENCE, 60)
			.always(player -> {
				if (player.getDeltaMovement().horizontalDistanceSqr() < 0.0004 && Gear.setForm(player, "library_reader") > 0) {
					Acts.heal(player, 0.015);
				}
			})
			.on(1, Kit.onHurt("File Away", 12, "With the whole set worn, an enemy that hits you from within three blocks is filed. It is cut for 230 and slowed hard for two seconds.", (player, attacker) -> {
				if (Gear.setForm(player, "library_reader") <= 0 || attacker.distanceToSqr(player) > 9) {
					return;
				}
				act.strike(player, attacker, 230);
				if (!Gear.resistsControl(attacker)) {
					Gear.slow(attacker, 90, 40);
				}
				Sfx.burst(player.level(), attacker.position().add(0, 1, 0), ParticleTypes.POOF, 16, 0.4);
				Acts.sound(player, "item.book.page_turn", 1.4, 0.6);
			})).winged().make();

		kit.gear("library_paper_knife", "Paper Knife", ItemKind.SWORD, true, "A long thin blade for opening what has been sealed. It has opened every scroll here and is not tired.",
			List.of(Kit.click("Slit", 60, 8, "A cut runs twelve blocks by three. Everything it crosses takes 245 and is slowed hard for two seconds.", player -> {
				act.lance(player, CREAM, 12, 3, 245).forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Gear.slow(each, 90, 40);
					}
				});
				Acts.sound(player, "item.axe.strip", 1.4, 1.4);
			})), DAMAGE, 205, STRENGTH, 80, CRIT_DAMAGE, 40, SPEED, 8);
		kit.gear("library_pneumatic_tube", "Pneumatic Tube", ItemKind.BOW, false, "A brass tube that sends a capsule from one desk to another. It will send one at anybody.",
			List.of(Kit.swing("Capsule", 40, 6, "A capsule goes where you look, within twenty six blocks. After a moment the ground there, four blocks wide, takes 270 and everything in it is slowed hard for two seconds.", player -> {
				Vec3 at = Acts.aim(player, 26);
				act.blast(player, at, HONEY, 4, 20, 270, hit -> hit.forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Gear.slow(each, 90, 40);
					}
				}));
				Sfx.line(player.level(), player.getEyePosition(), at.add(0, 1, 0), ParticleTypes.CRIT, 1.0);
				Acts.sound(player, "block.piston.extend", 1.2, 1.5);
			})), DAMAGE, 170, STRENGTH, 70, CRIT_CHANCE, 15, CRIT_DAMAGE, 60);
		kit.gear("library_date_stamp", "Date Stamp", ItemKind.MACE, false, "A rubber stamp the size of a fist on a short handle. The date on it is always the day a thing was due back.",
			List.of(Kit.onHit("Returned", 0, "Every hit stamps the target. The fifth stamp on the same target cuts it for 450.", (player, target) -> {
				int n = STAMPS.merge(target.getUUID(), 1, Integer::sum);
				if (n >= 5) {
					STAMPS.remove(target.getUUID());
					act.strike(player, target, 450);
					Acts.sound(player, "block.anvil.land", 1.2, 1.2);
					Sfx.burst(player.level(), target.position().add(0, 1, 0), ParticleTypes.CRIT, 20, 0.5);
				}
				if (STAMPS.size() > 200) {
					STAMPS.clear();
				}
			})), DAMAGE, 200, STRENGTH, 90, DEFENSE, 20);
		kit.gear("library_shelf_hook", "Shelf Hook", ItemKind.SPEAR, false, "A long pole with a hook on the end for getting down what is out of reach. Everything is.",
			List.of(Kit.click("Fetch", 55, 8, "A cut runs fourteen blocks by two. Everything it crosses takes 300 and is dragged toward you.", player -> {
				Vec3 from = player.position();
				act.lance(player, 0xB8905A, 14, 2, 300).forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Vec3 back = from.subtract(each.position()).normalize();
						each.setDeltaMovement(back.x * 1.1, 0.25, back.z * 1.1);
						each.needsSync = true;
					}
				});
				Acts.sound(player, "item.trident.throw", 1.2, 0.8);
			})), DAMAGE, 185, STRENGTH, 85, SPEED, 10);
		kit.gear("library_reading_lamp", "Reading Lamp", ItemKind.STAFF, false, "A brass lamp on a pole with a green shade. The light falls in a circle on whatever you are reading, and it is never far from a page.",
			List.of(Kit.click("Lamplight", 80, 12, "A cone of lamplight runs nine blocks. Everything in it is cut for two and two fifths times your hit and you mend 3% of your health.", player -> {
				Acts.sweep(player, HONEY, 9, 55, 2.4, 0.5);
				Acts.heal(player, 0.03);
				Acts.sound(player, "block.lantern.place", 1.4, 0.8);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "library_awl_pick", "Awl Pick", "A binder's awl grown to the size of a pick. It makes the holes the thread goes through, and then it makes more.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "library_trimmer_axe", "Trimmer Axe", "The blade of a paper guillotine on a haft. It cuts to the line and not a hair over.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "library_dust_scoop", "Dust Scoop", "A flat brass scoop for the dust on the lower shelves. It is always full.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "library_paste_hoe", "Paste Hoe", "A hoe with a brush on the back, for spreading the paste that holds spines on. It works the soil and the soil sticks.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "library_card_rod", "Card Rod", "A rod and a line with a library card on the hook. The fish do not have cards and are stopped at the desk.", null, INTELLIGENCE, 20);

		kit.charm("library_spectacles", "Spectacles", Items.STRING, "Round lenses on a loop of wire. Through them every word is perfectly sharp and means a little less.",
			"While you stand still you have 90 more Intelligence and 40 more Defense.", player -> {
				if (player.getDeltaMovement().horizontalDistanceSqr() < 0.0004) {
					act.buff(player, "library_spectacles", 1.5, INTELLIGENCE, 90, DEFENSE, 40);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("library_bookmark", "Bookmark", Items.LEATHER, "A silk ribbon with a tassel. It holds your place so well that you cannot lose it, even when you want to.",
			"While an enemy is within twelve blocks you have 40 more Strength and 30 more Speed.", player -> {
				if (!Gear.nearby(player.level(), player.position(), 12, Gear.enemies(player)).isEmpty()) {
					act.buff(player, "library_bookmark", 1.5, STRENGTH, 40, SPEED, 30);
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("library_fig_roll", "Fig Roll", Items.BREAD, "Fig paste in a roll of pastry, wrapped in a page of somebody's index. The index is edible too.", "Eat",
			"Heals 30% of your health and gives 50 more Defense for 25 seconds.", 25, player -> {
				Acts.heal(player, 0.30);
				act.buff(player, "library_fig_roll", 25, DEFENSE, 50);
			}, "minecraft:bread", 1, "minecraft:sweet_berries", 2);
		kit.food("library_papyrus_tea", "Papyrus Tea", Items.HONEY_BOTTLE, "A cup of pale tea steeped from reed. It tastes like the smell of a closed book.", "Drink",
			"Heals 15% of your health and gives 45 more Speed and 60 more Intelligence for 25 seconds.", 30, player -> {
				Acts.heal(player, 0.15);
				act.buff(player, "library_tea", 25, SPEED, 45, INTELLIGENCE, 60);
			}, "minecraft:sugar_cane", 2, "minecraft:honey_bottle", 1);
		kit.odd("library_lending_card", "Lending Card", Items.PAPER, "A card stamped with a date, a name and another date. Every date on it has passed.",
			Kit.click("Overdue", 40, 25, "Everything within eight blocks is marked overdue. It is held for three seconds and cut for 190, and you have 80 more Intelligence for six seconds.", player -> {
				Gear.nearby(player.level(), player.position(), 8, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 190);
					if (!Gear.resistsControl(each)) {
						Gear.slow(each, 95, 60);
					}
				});
				act.buff(player, "library_card", 6, INTELLIGENCE, 80);
				Sfx.circle(player.level(), player.position().add(0, 0.3, 0), 8, ParticleTypes.POOF, 30);
				Acts.sound(player, "block.note_block.bass", 1.4, 0.6);
			}));

		creatures(kit);
		site("library_reading_lodge", "The Reading Lodge", 4, "library_copyist", "library_copyist", "library_runner");
		site("library_copying_house", "The Copying House", 3, "library_runner", "library_copyist", "library_copyist");
		site("library_garden_court", "The Garden Court", 3, "library_runner", "library_runner", "library_copyist");
		kit.loot("library_reading_lodge", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("library_papyrus_tea", 1, 3, 0.6), Loot.rare("library_spectacles", 0.02));
		kit.loot("library_copying_house", Loot.drop("minecraft:ink_sac", 2, 6, 0.7), Loot.drop("library_fig_roll", 1, 3, 0.6), Loot.rare("library_bookmark", 0.02));
		kit.loot("library_garden_court", Loot.drop("minecraft:sugar_cane", 3, 8, 0.7), Loot.drop("library_fig_roll", 1, 2, 0.6));
		kit.loot("library_room_1", Loot.drop("minecraft:paper", 2, 6, 0.6), Loot.drop("minecraft:ink_sac", 1, 4, 0.5), Loot.drop("library_papyrus_tea", 1, 3, 0.6), Loot.rare("library_spectacles", 0.02));
		kit.loot("library_room_2", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("minecraft:ink_sac", 2, 5, 0.6), Loot.drop("library_fig_roll", 1, 3, 0.5), Loot.rare("library_bookmark", 0.02));
		kit.loot("library_room_3", Loot.drop("minecraft:paper", 4, 10, 0.7), Loot.drop("minecraft:ink_sac", 1, 4, 0.5), Loot.drop("library_papyrus_tea", 1, 3, 0.5), Loot.rare("library_bookmark", 0.02));
		kit.loot("library_room_4", Loot.drop("minecraft:paper", 2, 6, 0.6), Loot.drop("library_papyrus_tea", 2, 4, 0.7), Loot.drop("library_fig_roll", 1, 2, 0.4), Loot.rare("library_spectacles", 0.02));
		kit.loot("library_room_5", Loot.drop("minecraft:ink_sac", 3, 8, 0.7), Loot.drop("minecraft:paper", 2, 6, 0.6), Loot.drop("library_fig_roll", 1, 3, 0.5), Loot.rare("library_bookmark", 0.02));
		kit.loot("library_room_6", Loot.drop("minecraft:ink_sac", 3, 9, 0.7), Loot.drop("minecraft:sugar_cane", 2, 6, 0.6), Loot.drop("library_papyrus_tea", 1, 3, 0.5), Loot.rare("library_spectacles", 0.02));
		kit.loot("library_room_7", Loot.drop("minecraft:paper", 2, 6, 0.6), Loot.drop("library_fig_roll", 2, 4, 0.7), Loot.drop("library_papyrus_tea", 1, 2, 0.4), Loot.rare("library_bookmark", 0.02));
		kit.loot("library_room_8", Loot.drop("minecraft:paper", 4, 9, 0.7), Loot.drop("library_papyrus_tea", 1, 3, 0.5), Loot.drop("library_fig_roll", 1, 3, 0.5), Loot.rare("library_spectacles", 0.02));
		kit.loot("library_lighthouse", Loot.drop("minecraft:ink_sac", 2, 6, 0.6), Loot.drop("library_papyrus_tea", 2, 4, 0.6), Loot.drop("minecraft:gold_ingot", 1, 3, 0.3), Loot.rare("library_bookmark", 0.03));
		kit.loot("library_court_1", Loot.drop("library_fig_roll", 2, 5, 0.8), Loot.drop("minecraft:sugar_cane", 2, 6, 0.5), Loot.drop("library_papyrus_tea", 1, 2, 0.4));
		kit.loot("library_court_2", Loot.drop("minecraft:sugar_cane", 4, 10, 0.8), Loot.drop("library_papyrus_tea", 2, 4, 0.6), Loot.drop("minecraft:paper", 2, 5, 0.4));
		kit.loot("library_court_3", Loot.drop("library_papyrus_tea", 2, 4, 0.7), Loot.drop("minecraft:paper", 2, 6, 0.5), Loot.drop("library_fig_roll", 1, 2, 0.4));
		kit.loot("library_court_4", Loot.drop("minecraft:sugar_cane", 2, 6, 0.6), Loot.drop("library_fig_roll", 1, 3, 0.6), Loot.drop("minecraft:paper", 2, 6, 0.5));
		kit.loot("library_court_5", Loot.drop("library_papyrus_tea", 1, 3, 0.6), Loot.drop("library_fig_roll", 1, 3, 0.6), Loot.drop("minecraft:sugar_cane", 2, 5, 0.4), Loot.rare("library_spectacles", 0.02));
		kit.loot("library_town_01", Loot.drop("minecraft:paper", 3, 7, 0.7), Loot.drop("minecraft:ink_sac", 2, 5, 0.6), Loot.drop("library_papyrus_tea", 1, 3, 0.4), Loot.rare("library_bookmark", 0.02));
		kit.loot("library_town_02", Loot.drop("minecraft:paper", 3, 7, 0.7), Loot.drop("minecraft:gold_ingot", 1, 3, 0.4), Loot.drop("library_fig_roll", 1, 3, 0.4), Loot.rare("library_bookmark", 0.02));
		kit.loot("library_town_03", Loot.drop("minecraft:paper", 2, 5, 0.6), Loot.drop("library_fig_roll", 3, 7, 0.7), Loot.rare("library_spectacles", 0.02));
		kit.loot("library_town_04", Loot.drop("minecraft:paper", 3, 7, 0.7), Loot.drop("minecraft:sugar_cane", 3, 7, 0.7), Loot.drop("library_papyrus_tea", 1, 3, 0.4), Loot.rare("library_bookmark", 0.02));
		kit.loot("library_town_05", Loot.drop("minecraft:paper", 3, 7, 0.7), Loot.drop("minecraft:gold_ingot", 1, 3, 0.4), Loot.drop("library_papyrus_tea", 2, 5, 0.6), Loot.rare("library_spectacles", 0.02));
		kit.loot("library_town_06", Loot.drop("minecraft:ink_sac", 4, 9, 0.8), Loot.drop("minecraft:paper", 2, 5, 0.6), Loot.drop("library_fig_roll", 1, 3, 0.4), Loot.rare("library_bookmark", 0.02));
		kit.loot("library_town_07", Loot.drop("minecraft:sugar_cane", 3, 7, 0.7), Loot.drop("library_fig_roll", 2, 5, 0.6), Loot.drop("library_papyrus_tea", 1, 3, 0.4), Loot.rare("library_bookmark", 0.02));
		kit.loot("library_town_08", Loot.drop("library_papyrus_tea", 3, 7, 0.7), Loot.drop("library_fig_roll", 2, 5, 0.6), Loot.drop("minecraft:paper", 2, 5, 0.6), Loot.rare("library_spectacles", 0.02));
		kit.loot("library_town_09", Loot.drop("minecraft:paper", 2, 5, 0.6), Loot.drop("minecraft:ink_sac", 1, 3, 0.4), Loot.drop("library_fig_roll", 3, 7, 0.7), Loot.rare("library_spectacles", 0.02));
		kit.loot("library_town_10", Loot.drop("minecraft:paper", 2, 5, 0.6), Loot.drop("minecraft:gold_ingot", 2, 5, 0.6), Loot.drop("library_papyrus_tea", 2, 5, 0.6), Loot.rare("library_bookmark", 0.02));
		kit.loot("library_town_11", Loot.drop("minecraft:paper", 2, 5, 0.6), Loot.drop("minecraft:sugar_cane", 2, 5, 0.6), Loot.drop("minecraft:gold_ingot", 1, 3, 0.4), Loot.rare("library_spectacles", 0.02));
		kit.loot("library_town_12", Loot.drop("library_fig_roll", 3, 7, 0.7), Loot.drop("library_papyrus_tea", 2, 5, 0.6), Loot.drop("minecraft:paper", 2, 5, 0.6), Loot.rare("library_bookmark", 0.02));
		kit.loot("library_town_13", Loot.drop("minecraft:paper", 4, 9, 0.8), Loot.drop("minecraft:sugar_cane", 1, 3, 0.4), Loot.drop("library_fig_roll", 1, 3, 0.4), Loot.rare("library_bookmark", 0.02));
		kit.loot("library_town_14", Loot.drop("minecraft:paper", 2, 5, 0.6), Loot.drop("minecraft:gold_ingot", 2, 5, 0.6), Loot.drop("library_papyrus_tea", 1, 3, 0.4), Loot.rare("library_spectacles", 0.02));
		kit.loot("library_quay_crane", Loot.drop("minecraft:paper", 3, 7, 0.7), Loot.drop("minecraft:sugar_cane", 2, 5, 0.6), Loot.drop("library_papyrus_tea", 1, 3, 0.4), Loot.rare("library_bookmark", 0.02));
		kit.loot("library_quay_shed", Loot.drop("minecraft:paper", 3, 7, 0.7), Loot.drop("minecraft:ink_sac", 2, 5, 0.6), Loot.drop("minecraft:gold_ingot", 1, 3, 0.4), Loot.rare("library_spectacles", 0.02));
		kit.loot("library_quay_stairs", Loot.drop("minecraft:sugar_cane", 2, 5, 0.6), Loot.drop("library_fig_roll", 2, 5, 0.6), Loot.drop("minecraft:paper", 1, 3, 0.4), Loot.rare("library_bookmark", 0.02));
		kit.loot("library_quay_market", Loot.drop("library_fig_roll", 3, 7, 0.7), Loot.drop("library_papyrus_tea", 3, 7, 0.7), Loot.drop("minecraft:sugar_cane", 1, 3, 0.4), Loot.rare("library_spectacles", 0.02));
		kit.loot("library_ship_1", Loot.drop("minecraft:paper", 3, 7, 0.7), Loot.drop("library_fig_roll", 3, 7, 0.7), Loot.drop("library_papyrus_tea", 2, 5, 0.6), Loot.rare("library_bookmark", 0.02));
		kit.loot("library_ship_2", Loot.drop("minecraft:paper", 4, 9, 0.8), Loot.drop("minecraft:ink_sac", 3, 7, 0.7), Loot.drop("minecraft:sugar_cane", 1, 3, 0.4), Loot.rare("library_spectacles", 0.02));
		kit.loot("library_stacks_room", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("library_papyrus_tea", 2, 4, 0.8));
		kit.loot("library_cache", Loot.drop("minecraft:paper", 6, 14, 0.9), Loot.drop("library_fig_roll", 2, 4, 0.8), Loot.drop("library_papyrus_tea", 2, 3, 0.8),
			Loot.drop("minecraft:gold_ingot", 3, 8, 0.7), Loot.rare("library_spectacles", 0.12), Loot.rare("library_bookmark", 0.12));
	}

	private void creatures(Kit kit) {
		copyist = kit.creature(MobType.define("library_copyist", EntityTypes.ZOMBIE).name("Copyist").hp(24).speed(0.8).every(100, mob -> {
			// It flicks a line of ink across the floor. The dark line is the ink. Step off it.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 9 && player.distanceToSqr(mob) < 400) {
				Vec3 from = mob.position(), to = player.position();
				Telegraph.line((ServerLevel) mob.level(), from, to, 1.6, 30, INK).onFire(() -> {
					if (player.isAlive() && near(from, to, player.position()) <= 1.4) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.05).knockback(0));
						Acts.effect(player, MobEffects.BLINDNESS, 1.5, 0);
					}
				});
				Acts.sound(mob, "entity.squid.squirt", 1.0, 1.4);
			}
		}), Look.suit("library_copyist").withHead());
		runner = kit.creature(MobType.define("library_runner", EntityTypes.HUSK).name("Page Runner").hp(20).speed(1.1).every(120, mob -> {
			// It drops the stack of scrolls it carries. The cream ring is where they land. Stay out of it.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 196) {
				Vec3 at = player.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 2.8, 30, CREAM).onFire(() -> {
					Sfx.circle((ServerLevel) mob.level(), at.add(0, 0.3, 0), 2.8, ParticleTypes.POOF, 24);
					if (player.isAlive() && player.position().distanceTo(at) <= 2.8) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.07).knockback(0.6));
					}
				});
				Acts.sound(mob, "item.book.put", 1.2, 0.8);
			}
		}), Look.suit("library_runner").withHead());
		MobType warden = kit.creature(MobType.define("library_warden", EntityTypes.VINDICATOR).name("Stack Warden").hp(44).speed(1.0).scale(1.2)
			.equip(EquipmentSlot.MAINHAND, "minecraft:stick").every(60, mob -> {
				// It swings a ladder along a line to clear the aisle. Step off the line.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 16 && player.distanceToSqr(mob) < 400) {
					Vec3 from = mob.position(), to = player.position();
					Telegraph.line((ServerLevel) mob.level(), from, to, 2.0, 36, 0xB8905A).onFire(() -> {
						if (player.isAlive() && near(from, to, player.position()) <= 1.6) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.09).knockback(0.9));
						}
					});
					Acts.sound(mob, "block.ladder.step", 1.2, 0.6);
				}
			}), Look.suit("library_warden").withHead());
		local(copyist, 6);
		local(runner, 5);
		hunter(warden);
		body = kit.creature(CopyBoss.body("library_shelver", "The Shelver", EntityTypes.ZOMBIE, 2.4), null);
	}

	private static double near(Vec3 a, Vec3 b, Vec3 p) {
		Vec3 ab = b.subtract(a);
		double len = ab.lengthSqr();
		double t = len < 1.0E-6 ? 0 : Math.clamp(p.subtract(a).dot(ab) / len, 0, 1);
		return a.add(ab.scale(t)).distanceTo(p);
	}

	@Override
	public BlockPos subjectSite(com.civilcraft.world.copies.CopySites sites) {
		return super.subjectSite(sites);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new Shelver(this, level, centre, participants);
	}

	/**
	 * The Shelver: a long figure on a ladder with arms enough to hold a scroll in each. It puts everything back. Rings are marked under
	 * everybody and the ladders roll along the floor in lanes, aisles of shelf slide in turn so that the safe way moves, and in the second
	 * half it writes the catalogue of the catalogue in rings inside rings and then holds still to enter the last line.
	 */
	private static final class Shelver extends CopyBoss {
		private long writingUntil;

		Shelver(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("library_spectacles", 0.06), rare("library_bookmark", 0.06));
			basicAttack(pct(8), 1.8);
			move(circles("Put Back", HONEY, 3.2, 12, null, target -> {
				List<Vec3> spots = new ArrayList<>(everyone());
				spots.addAll(round(target.position(), 2, 4.5, boss().getRandom().nextDouble() * 6));
				return spots;
			}), 1.5, 9);
			move(rollingLadders(), 1.7, 12);
			move(aisles(), 1.8, 14);
			move(quiet(), 1.6, 12);
			move(overdue().fromPhase(2), 1.9, 14);
			move(catalogue().fromPhase(2), 2.0, 16);
			phase(0.5, () -> {
				say("&6Everything is out of place. It begins to put it all back at once.");
				call(copyist, 2, 10);
			});
			phase(0.25, () -> {
				say("&6It lists the list. The list lists itself.");
				call(runner, 2, 10);
			});
		}

		@Override
		protected double damageTakenScale() {
			return level().getGameTime() < writingUntil ? 1.7 : 0.55;
		}

		/** Two ladders roll the length of the floor on their rails, side by side, at the people there. */
		private Move rollingLadders() {
			return Move.of("Rolling Ladder", (fight, target, windup) -> {
				List<Vec3> aim = new ArrayList<>(everyone());
				if (aim.isEmpty()) {
					aim.add(target.position());
				}
				double turn = boss().getRandom().nextDouble() * Math.PI;
				Vec3 along = new Vec3(Math.cos(turn), 0, Math.sin(turn));
				for (int i = 0; i < 2; i++) {
					Vec3 at = aim.get(i % aim.size());
					Vec3 from = at.subtract(along.scale(18)), to = at.add(along.scale(18));
					Telegraph mark = Telegraph.line(level(), from, to, 4.0, (int) windup + i * 14, 0xB8905A);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(15), 1.4, from);
						Sfx.line(level(), from.add(0, 1, 0), to.add(0, 1, 0), ParticleTypes.CLOUD, 1.4);
						Acts.sound(level(), at, "block.ladder.step", 2.0, 0.5);
					});
				}
				Acts.sound(boss(), "block.chain.place", 3, 0.5);
			});
		}

		/** Three aisles of shelf stand across the floor and slide in turn. The gaps between them are safe. */
		private Move aisles() {
			return Move.of("Shelves Shift", (fight, target, windup) -> {
				Vec3 mid = boss().position();
				double turn = boss().getRandom().nextDouble() * Math.PI;
				Vec3 along = new Vec3(Math.cos(turn), 0, Math.sin(turn)), across = new Vec3(-along.z, 0, along.x);
				for (int i = -1; i <= 1; i++) {
					Vec3 from = mid.add(across.scale(i * 8)).subtract(along.scale(22)), to = mid.add(across.scale(i * 8)).add(along.scale(22));
					Telegraph mark = Telegraph.line(level(), from, to, 3.6, (int) windup + (i + 1) * 12, CREAM);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(13), 1.2, mid);
						Sfx.line(level(), from.add(0, 1, 0), to.add(0, 1, 0), ParticleTypes.POOF, 1.4);
						Acts.sound(boss(), "block.wooden_door.close", 2.0, 0.6);
					});
				}
			});
		}

		/** A wide ring of hush under everybody: whoever is in it takes the hit and is slowed. */
		private Move quiet() {
			return Move.of("Quiet Please", (fight, target, windup) -> {
				say("&6Quiet, please.");
				for (Vec3 at : everyone()) {
					Telegraph mark = Telegraph.circle(level(), at, 4.2, (int) windup, INK);
					fight.mark(mark, () -> {
						for (ServerPlayer player : fight.hit(mark, pct(10), 0.2, at)) {
							Acts.effect(player, MobEffects.SLOWNESS, 2, 2);
						}
						Acts.sound(boss(), "block.wool.place", 2, 0.6);
					});
				}
			});
		}

		/** A ring is marked on each person and another is marked a little later in the same place. Step out of both. */
		private Move overdue() {
			return Move.of("Overdue", (fight, target, windup) -> {
				for (Vec3 at : everyone()) {
					for (int i = 0; i < 2; i++) {
						Telegraph mark = Telegraph.circle(level(), at, 3.0 + i, (int) windup + i * 22, 0xC24A38);
						fight.mark(mark, () -> {
							fight.hit(mark, pct(9), 0.6, at);
							Acts.sound(boss(), "block.note_block.bell", 2, 0.7);
						});
					}
				}
			});
		}

		/** Rings inside rings round the middle: the catalogue of the catalogue. After the last it holds still and takes a great deal. */
		private Move catalogue() {
			return Move.of("The Catalogue", (fight, target, windup) -> {
				say("&6It enters the last line. The last line is this line.");
				Vec3 at = boss().position();
				for (int i = 0; i < 3; i++) {
					Telegraph mark = Telegraph.ring(level(), at, 3.0 + i * 8, 6.5 + i * 8, (int) windup + i * 18, HONEY);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(15), 1.0, at);
						Sfx.circle(level(), at.add(0, 0.3, 0), 20, ParticleTypes.CRIT, 40);
					});
				}
				writingUntil = level().getGameTime() + (long) windup + 3 * 18 + 20 * 5;
				Acts.sound(boss(), "item.book.page_turn", 3, 0.5);
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState robe = Blk.of("yellow_concrete"), dark = Blk.of("brown_concrete"), pale = Blk.of("white_concrete"), wood = Blk.of("birch_planks"), ink = Blk.of("blue_concrete");
			Body man = Body.on(boss())
				.block(wood, -3.5, 0, 0, 0.9f, 22f, 0.9f).block(wood, 3.5, 0, 0, 0.9f, 22f, 0.9f)
				.block(wood, 0, 6.0, 0, 8f, 0.7f, 0.7f).block(wood, 0, 12.0, 0, 8f, 0.7f, 0.7f).block(wood, 0, 18.0, 0, 8f, 0.7f, 0.7f)
				.block(robe, 0, 8.0, 0, 3.0f, 12.0f, 2.0f).block(dark, 0, 20.5, 0, 2.0f, 2.2f, 2.0f).block(pale, 0, 22.4, 0, 2.4f, 0.8f, 2.4f)
				.block(robe, -3.0, 16.0, 0, 3.0f, 0.8f, 0.8f).block(robe, 3.0, 16.0, 0, 3.0f, 0.8f, 0.8f).block(robe, -3.0, 12.5, 0, 3.0f, 0.8f, 0.8f).block(robe, 3.0, 12.5, 0, 3.0f, 0.8f, 0.8f)
				.block(pale, -4.6, 16.5, 0, 0.9f, 1.8f, 0.9f).block(pale, 4.6, 16.5, 0, 0.9f, 1.8f, 0.9f).block(ink, -4.6, 13.0, 0, 0.9f, 1.8f, 0.9f).block(ink, 4.6, 13.0, 0, 0.9f, 1.8f, 0.9f);
			man.start();
			onCleanup(man::stop);
		}
	}
}
