package com.civilcraft.world.copies;

import com.civilcraft.CivilCraft;
import com.civilcraft.world.copies.land.Dresser;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import com.civilcraft.world.copies.piece.SetPiece;
import com.civilcraft.world.structure.Joins;
import com.civilcraft.world.structure.Notes;
import com.civilcraft.world.structure.Placer;
import com.civilcraft.world.structure.SiteLoot;
import com.civilcraft.world.structure.StructureSpec;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.Container;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import org.jspecify.annotations.Nullable;

/**
 * Where a copy's structures stand. The world is cut into cells and each cell has at most one, at a spot worked out from the
 * seed, so there is no list of them and no limit on how many there are. A structure is built piece by piece as the chunks it
 * crosses are made. Two places are fixed: where people come out, and the boss's place, which holds the way down.
 */
public final class CopySites {
	/** The furthest a structure may reach from its low corner, in chunks. */
	private static final int REACH = 8;
	private static final int FOUNDATION = 28;
	/** The boss's place is a short walk from the arrival, so a visit is about the copy and not the trek. */
	static final int BOSS_NEAREST = 160;
	static final int BOSS_FURTHEST = 280;
	/** How far out the copy's further copies of the boss's place may stand. */
	static final int ROOM_FURTHEST = 400;
	static final int BOSS_CLEAR = 80;
	/** Kept clear round the arrival and the boss's place. */
	private static final int CLEAR = 70;
	/** The land keeps this many blocks over the floor of a place free, however low the place is. */
	private static final int AIR = 8;
	/**
	 * How the places of a copy are chosen. 1 looked at the corners of the ground under each of them, 2 looks at all of it and at the land
	 * round the way in. Ground that is made keeps the way it was made with, or its structures would stand where nobody looks for them.
	 */
	static final int LAYOUT = 2;

	/** A structure that stands, or will once its ground is made. {@code x}, {@code y} and {@code z} are its low corner. */
	public record Placed(String key, String name, StructureSpec spec, int x, int y, int z, int rotation, int sink, List<String> guards) {
		public int width() {
			return Placer.width(spec, rotation);
		}

		public int depth() {
			return Placer.depth(spec, rotation);
		}

		public int middleX() {
			return x + width() / 2;
		}

		public int middleZ() {
			return z + depth() / 2;
		}

		/** Where a block of the spec ends up. */
		public BlockPos at(int sx, int sy, int sz) {
			int[] turned = Placer.turn(spec, rotation, sx, sz);
			return new BlockPos(x + turned[0], y + sy, z + turned[1]);
		}

		/** The middle of a named zone's floor, or the middle of the structure when it has none of that name. */
		public BlockPos zone(String zone) {
			StructureSpec.Zone box = spec.zone(zone);
			return box == null ? new BlockPos(middleX(), y + 1, middleZ())
				: at((box.minX() + box.maxX()) / 2, box.minY(), (box.minZ() + box.maxZ()) / 2);
		}
	}

	/** Tells biomes apart, so the arrival can be put where several meet. */
	@FunctionalInterface
	public interface Biomes {
		Object at(int x, int z);
	}

	private final Copy copy;
	private final Land land;
	private final long seed;
	private final int layout;
	private final Map<Long, List<Placed>> drawn = new ConcurrentHashMap<>(), cells = new ConcurrentHashMap<>();
	private final BlockPos arrival;
	private final List<Placed> bossPlaces;
	/** What the copy says stands at set spots. */
	private final List<Copy.Stand> stands;
	/** The subject's, the thin point's and the post's own structures and those at set spots, each standing once. */
	private final List<Placed> once;
	/** The keys of those that stand on a floor made for them. */
	private final Set<String> laid = new HashSet<>();
	/** What holds the doorway people come in by, behind where they step out. */
	private final @Nullable Placed works;

	CopySites(Copy copy, Land land, long seed, Biomes biomes, int layout) {
		this.copy = copy;
		this.land = land;
		this.seed = seed;
		this.layout = layout;
		this.stands = copy.stands();
		this.arrival = chooseArrival(biomes);
		this.bossPlaces = chooseBossPlaces();
		this.once = chooseOnce();
		StructureSpec spec = Gates.isDark() ? null : StructureSpec.load(Threshold.works(copy));
		BlockPos corner = Threshold.corner(Gates.threshold(arrival));
		this.works = spec == null ? null : new Placed("works", "The Doorway", spec, corner.getX(), corner.getY(), corner.getZ(), 0, 0, List.of());
	}

	/** Which {@link #LAYOUT} the places were chosen by. */
	int layout() {
		return layout;
	}

	/** The works that hold the doorway people come in by. */
	@Nullable Placed works() {
		return works;
	}

	public BlockPos arrival() {
		return arrival;
	}

	public long seed() {
		return seed;
	}

	/** The top solid block of open ground at a column. */
	public int surface(int x, int z) {
		return land.surface(x, z);
	}

	/** The land's set pieces. */
	public List<SetPiece> pieces() {
		return land.pieces();
	}

	/** A spot a set piece names, such as {@code subject}, {@code thin} or {@code post}, or null when none does. */
	public @Nullable BlockPos pieceZone(String zone) {
		for (SetPiece piece : land.pieces()) {
			BlockPos at = piece.zone(zone);
			if (at != null) {
				return at;
			}
		}
		return null;
	}

	/** How much worse a spot is for standing in a set piece. */
	private double inPiece(int x, int z) {
		return SetPiece.anyCovers(land.pieces(), x, z) ? 200 : 0;
	}

	private @Nullable BlockPos subject;
	private @Nullable BlockPos thinPoint;
	private @Nullable BlockPos post;
	private boolean found;

	/**
	 * Asks the copy once where its subject, thin point and post are. Looking for them reads a lot of land, so it is done while the copy is
	 * prepared and never by the server's thread.
	 */
	synchronized void find() {
		if (!found) {
			thinPoint = copy.thinPointSite(this);
			subject = copy.subjectSite(this);
			post = copy.postSite(this);
			found = true;
		}
	}

	/** Where the subject stands, or null when the copy has nowhere for it. */
	public @Nullable BlockPos subject() {
		find();
		return subject;
	}

	/** Where the thin point is. */
	public BlockPos thinPoint() {
		find();
		return thinPoint;
	}

	/** Where the post is, or null when the copy has none. */
	public @Nullable BlockPos post() {
		find();
		return post;
	}

	/** Which way from the way in the thin point lies, picked from the seed. Subject and post go other ways. */
	private double turn() {
		return Noise.unit(Noise.hash(seed, 91, 7)) * Math.PI * 2;
	}

	/** Open ground 320 to 440 blocks from the way in, clear of the boss's places, picked from the seed. */
	public BlockPos plainThinPoint() {
		double turn = turn();
		int bestX = arrival.getX(), bestZ = arrival.getZ();
		double bestScore = Double.MAX_VALUE;
		for (int i = 0; i < 24; i++) {
			double angle = turn + (i % 8 - 4) * 0.12, far = 320 + 60 * (i / 8);
			int x = arrival.getX() + (int) Math.round(Math.cos(angle) * far), z = arrival.getZ() + (int) Math.round(Math.sin(angle) * far);
			int finalX = x, finalZ = z;
			double score = steep(x, z, 6) + inPiece(x, z) + (height(x, z) <= land.seaLevel() && !copy.floats() ? 50 : 0)
				+ (bossPlaces.stream().anyMatch(boss -> close(finalX, finalZ, boss.middleX(), boss.middleZ(), 90)) ? 100 : 0);
			if (score < bestScore) {
				bestScore = score;
				bestX = x;
				bestZ = z;
			}
		}
		return new BlockPos(bestX, land.surface(bestX, bestZ) + 1, bestZ);
	}

	/** The copy's first kind of structure nearest a spot 260 blocks out the other way from the thin point. */
	public @Nullable BlockPos plainSubject() {
		Placed placed = nearestOf(copy.sites().isEmpty() ? null : copy.sites().getFirst().spec(), turn() + Math.PI, 260, null);
		return placed == null ? null : placed.zone("subject");
	}

	/** The structure of a spec that stands once for the subject, the thin point or the post, or null. */
	public @Nullable Placed standing(@Nullable String spec) {
		if (spec == null) {
			return null;
		}
		for (Placed placed : once) {
			if (placed.spec().id().equals(spec)) {
				return placed;
			}
		}
		return null;
	}

	private List<Placed> chooseOnce() {
		List<Placed> places = new ArrayList<>();
		standOnce(places, "thin_point", copy.thinPointPlace(), plainThinPoint(), 0);
		standOnce(places, "subject", copy.subjectPlace(), spotOut(turn() + Math.PI, 220, 300), 1);
		standOnce(places, "post", copy.postPlace(), spotOut(turn() + Math.PI / 2, 130, 190), 2);
		for (Copy.Stand stand : stands) {
			StructureSpec spec = StructureSpec.load(stand.spec());
			if (spec != null) {
				// One of the copy's usual kinds at a set spot keeps its name and its people.
				Copy.Site kind = copy.sites().stream().filter(site -> site.spec().equals(stand.spec())).findFirst().orElse(null);
				Placed placed = place("stand_" + stand.spec() + "@" + stand.x() + "," + stand.z(), kind == null ? copy.name : kind.name(), spec, stand.x(), stand.z(), stand.rotation(), stand.sink(), kind == null ? List.of() : kind.guards());
				places.add(placed);
				if (stand.laid()) {
					laid.add(placed.key());
				}
			}
		}
		return List.copyOf(places);
	}

	private void standOnce(List<Placed> places, String key, @Nullable String id, BlockPos spot, int salt) {
		StructureSpec spec = id == null ? null : StructureSpec.load(id);
		if (spec != null) {
			int rotation = (int) (Noise.unit(Noise.hash(seed, 79, salt)) * 4);
			places.add(place(key, copy.name, spec, spot.getX(), spot.getZ(), rotation, 0, List.of()));
		}
	}

	/** The most level dry spot so far out round a turn from the way in, clear of the boss's places. */
	private BlockPos spotOut(double angle, int from, int to) {
		int bestX = arrival.getX(), bestZ = arrival.getZ();
		double bestScore = Double.MAX_VALUE;
		for (int i = 0; i < 24; i++) {
			double a = angle + (i % 8 - 4) * 0.12, far = from + (to - from) * (i / 8) / 2.0;
			int x = arrival.getX() + (int) Math.round(Math.cos(a) * far), z = arrival.getZ() + (int) Math.round(Math.sin(a) * far);
			int finalX = x, finalZ = z;
			double score = steep(x, z, 10) + inPiece(x, z) + (height(x, z) <= land.seaLevel() && !copy.floats() ? 50 : 0)
				+ (bossPlaces.stream().anyMatch(boss -> close(finalX, finalZ, boss.middleX(), boss.middleZ(), 90)) ? 100 : 0);
			if (score < bestScore) {
				bestScore = score;
				bestX = x;
				bestZ = z;
			}
		}
		return new BlockPos(bestX, land.surface(bestX, bestZ) + 1, bestZ);
	}

	/** One of the copy's own structures near the way in, never the one the subject is in. */
	public @Nullable BlockPos plainPost() {
		Placed subjectPlace = nearestOf(copy.sites().isEmpty() ? null : copy.sites().getFirst().spec(), turn() + Math.PI, 260, null);
		Placed placed = nearestOf(copy.sites().isEmpty() ? null : copy.sites().getLast().spec(), turn() + Math.PI / 2, 160, subjectPlace);
		return placed == null ? null : placed.zone("post");
	}

	/** How far out structures are looked for, one circle after the other. Working out where one stands reads a few hundred heights. */
	private static final int[] CIRCLES = {260, 480, 900};

	/** The structure of a spec nearest a spot so far out at so much of a turn, or of any spec when none of that one stands near. */
	private @Nullable Placed nearestOf(@Nullable String spec, double angle, int far, @Nullable Placed not) {
		if (spec == null) {
			return null;
		}
		int x = arrival.getX() + (int) Math.round(Math.cos(angle) * far), z = arrival.getZ() + (int) Math.round(Math.sin(angle) * far);
		Placed found = nearest(x, z, placed -> placed.spec().id().equals(spec) && !bossPlaces.contains(placed) && (not == null || !placed.key().equals(not.key())));
		return found != null ? found : nearest(x, z, placed -> !bossPlaces.contains(placed) && (not == null || !placed.key().equals(not.key())));
	}

	/** The nearest structure to a spot that will do, within 900 blocks. */
	public @Nullable Placed nearest(int x, int z, java.util.function.Predicate<Placed> wanted) {
		for (int range : CIRCLES) {
			Placed found = near(x, z, range).stream().filter(wanted).min(Comparator.comparingDouble(placed -> Math.hypot(placed.middleX() - x, placed.middleZ() - z))).orElse(null);
			if (found != null) {
				return found;
			}
		}
		return null;
	}

	/** The first of the boss's places, the one the compasses and the teams go by. Null where there is no boss. */
	public @Nullable Placed bossPlace() {
		return bossPlaces.isEmpty() ? null : bossPlaces.getFirst();
	}

	/** Every place the boss can be woken in, each with a way down. */
	public List<Placed> bossPlaces() {
		return bossPlaces;
	}

	/** The boss's place nearest a spot, or null where there is no boss. */
	public @Nullable Placed nearestBossPlace(double x, double z) {
		Placed best = null;
		for (Placed place : bossPlaces) {
			if (best == null || Math.hypot(place.middleX() - x, place.middleZ() - z) < Math.hypot(best.middleX() - x, best.middleZ() - z)) {
				best = place;
			}
		}
		return best;
	}

	/** Somewhere dry and fairly level where as many biomes as can be meet, within two thousand blocks of the middle. */
	private BlockPos chooseArrival(Biomes biomes) {
		BlockPos hint = copy.arrivalHint();
		if (hint != null) {
			return new BlockPos(hint.getX(), land.surface(hint.getX(), hint.getZ()) + 1, hint.getZ());
		}
		BlockPos best = null;
		double bestScore = -Double.MAX_VALUE;
		for (int i = 0; i < 160; i++) {
			double angle = i * 2.399963, far = 140 * Math.sqrt(i);
			int x = (int) Math.round(Math.cos(angle) * far), z = (int) Math.round(Math.sin(angle) * far);
			int y = land.surface(x, z);
			if (y <= land.seaLevel() || SetPiece.anyCovers(land.pieces(), x, z)) {
				continue;
			}
			Set<Object> near = new HashSet<>();
			for (int ring = 120; ring <= 480; ring += 120) {
				for (int a = 0; a < 8; a++) {
					near.add(biomes.at(x + (int) (Math.cos(a * Math.PI / 4) * ring), z + (int) (Math.sin(a * Math.PI / 4) * ring)));
				}
			}
			double score = Math.min(near.size(), 6) * 10 - steep(x, z, 8) * 2 - far / 400;
			if (score > bestScore && layout > 1) {
				// The works of the doorway are wide, and nobody should step out into a pit.
				score -= uneven(x, z, 22) * 3;
			}
			if (score > bestScore) {
				bestScore = score;
				best = new BlockPos(x, y + 1, z);
			}
		}
		return best != null ? best : new BlockPos(0, Math.max(land.surface(0, 0), land.seaLevel()) + 1, 0);
	}

	/** About how high the land is at a spot, asked where the land is quick to answer. */
	private int height(int x, int z) {
		int grain = layout > 1 ? land.grain() : 1;
		return grain == 1 ? land.surface(x, z) : land.surface(Math.floorDiv(x, grain) * grain, Math.floorDiv(z, grain) * grain);
	}

	/** How many blocks the ground rises and falls within {@code reach} of a spot. */
	private int steep(int x, int z, int reach) {
		int low = Integer.MAX_VALUE, high = Integer.MIN_VALUE;
		for (int dx = -reach; dx <= reach; dx += reach) {
			for (int dz = -reach; dz <= reach; dz += reach) {
				int y = height(x + dx, z + dz);
				low = Math.min(low, y);
				high = Math.max(high, y);
			}
		}
		return high - low;
	}

	/** Whether a square meets one of the structures that stand at set spots, or comes near a street or a quay of them. */
	private boolean onStand(int x, int z, int half) {
		for (Copy.Stand stand : stands) {
			StructureSpec spec = StructureSpec.load(stand.spec());
			int room = half + (stand.laid() ? STREET : 0);
			if (spec != null && Math.abs(stand.x() - x) < room + Placer.width(spec, stand.rotation()) / 2 && Math.abs(stand.z() - z) < room + Placer.depth(spec, stand.rotation()) / 2) {
				return true;
			}
		}
		return false;
	}

	/** What a spot scores in water, and where something great stands already. */
	private static final int WET = 60, TAKEN = 1000;
	/** Room that is kept before a row of houses or ships. */
	private static final int STREET = 44;

	/** Somewhere a structure might stand, the better the lower its score. */
	private record Spot(int x, int z, double score) {
	}

	/** The best of a few spots, after a closer look at the land under the six that did best so far. */
	private Spot levelest(List<Spot> tries, int half) {
		if (layout == 1) {
			return tries.stream().min(Comparator.comparingDouble(Spot::score)).orElseThrow();
		}
		return tries.stream().sorted(Comparator.comparingDouble(Spot::score)).limit(6)
			.map(spot -> new Spot(spot.x(), spot.z(), spot.score() + uneven(spot.x(), spot.z(), half)))
			.min(Comparator.comparingDouble(Spot::score)).orElseThrow();
	}

	/** How far the land in a square strays from its middle height: the worst of 25 places in it and all of them on average. */
	private double uneven(int x, int z, int half) {
		int[] heights = new int[25];
		double middle = 0, worst = 0, all = 0;
		for (int i = 0; i < 25; i++) {
			heights[i] = height(x + half * (i % 5 - 2) / 2, z + half * (i / 5 - 2) / 2);
			middle += heights[i] / 25.0;
		}
		for (int height : heights) {
			worst = Math.max(worst, Math.abs(height - middle));
			all += Math.abs(height - middle) / 25;
		}
		return worst + 2 * all;
	}

	private static double lowest(List<Spot> spots) {
		return spots.stream().mapToDouble(Spot::score).min().orElse(TAKEN);
	}

	/** A spot for one of the boss's places, with what speaks against it: a slope, water and above all something great that stands there. */
	private Spot bossSpot(double angle, double far, int reach) {
		int x = arrival.getX() + (int) (Math.cos(angle) * far), z = arrival.getZ() + (int) (Math.sin(angle) * far);
		return new Spot(x, z, steep(x, z, reach) + (height(x, z) <= land.seaLevel() ? WET : 0)
			+ (SetPiece.anyMeets(land.pieces(), x - reach, z - reach, x + reach, z + reach, 8) || layout > 1 && onStand(x, z, reach + 8) ? TAKEN : 0));
	}

	/** The boss's places round the arrival, each in a slice of its own so no two crowd. The first is the nearest. */
	private List<Placed> chooseBossPlaces() {
		StructureSpec spec = copy.bossPlace().isEmpty() ? null : StructureSpec.load(copy.bossPlace());
		if (spec == null) {
			return List.of();
		}
		int rooms = copy.bossStands().isEmpty() ? Math.max(1, copy.bossRooms()) : copy.bossRooms();
		double turn = Noise.unit(Noise.hash(seed, 77, 3)) * Math.PI * 2, step = Math.min(0.12, Math.PI * 2 / rooms * 0.35 / 6);
		// Its edge stays well clear of the arrival, however wide the place is.
		double nearest = Math.max(BOSS_NEAREST, Math.max(spec.sizeX(), spec.sizeZ()) / 2.0 + BOSS_CLEAR);
		List<Placed> places = new ArrayList<>();
		for (int room = 0; room < rooms; room++) {
			double furthest = Math.max(room == 0 ? BOSS_FURTHEST : ROOM_FURTHEST, nearest), from = room == 0 ? nearest : (nearest + furthest) / 2;
			double toward = turn + room * Math.PI * 2 / rooms;
			int reach = Math.max(spec.sizeX(), spec.sizeZ()) / 2;
			List<Spot> tries = new ArrayList<>();
			for (int i = 0; i < 48; i++) {
				tries.add(bossSpot(toward + (i % 12 - 6) * step, from + (furthest - from) * (i / 12) / 3.0, reach));
			}
			// A great building or a sea may fill all of its slice. Then it stands on the other side of that, or in the water when there is no other side.
			double best = lowest(tries);
			for (double far = furthest + 48; layout > 1 && best >= WET && far < furthest + (best >= TAKEN ? 1500 : 600); far += 48) {
				List<Spot> ring = new ArrayList<>();
				for (int i = 0; i < 12; i++) {
					ring.add(bossSpot(toward + (i - 6) * step, far, reach));
				}
				double least = lowest(ring);
				if (least < (best >= TAKEN ? TAKEN : WET)) {
					tries.addAll(ring);
					best = least;
				}
			}
			Spot spot = levelest(tries, reach);
			int rotation = (int) (Noise.unit(Noise.hash(seed, 78, 3 + room)) * 4);
			places.add(place(room == 0 ? "boss" : "boss_" + room, copy.name, spec, spot.x(), spot.z(), rotation, copy.bossSink(), List.of()));
		}
		for (Copy.Stand stand : copy.bossStands()) {
			StructureSpec set = StructureSpec.load(stand.spec());
			if (set != null) {
				places.add(place("boss_" + places.size(), copy.name, set, stand.x(), stand.z(), stand.rotation(), copy.bossSink(), List.of()));
			}
		}
		return List.copyOf(places);
	}

	/**
	 * Builds what is missing of one of the boss's places in ground that was made before the place stood there, as in a world made
	 * before the places moved. Only chunks that are loaded are looked at. True once every chunk it crosses has it standing.
	 */
	boolean mend(net.minecraft.server.level.ServerLevel level, Placed placed) {
		boolean whole = true;
		for (int cx = placed.x() >> 4; cx <= placed.x() + placed.width() - 1 >> 4; cx++) {
			for (int cz = placed.z() >> 4; cz <= placed.z() + placed.depth() - 1 >> 4; cz++) {
				if (!level.hasChunkAt(cx << 4, cz << 4)) {
					whole = false;
					continue;
				}
				ChunkPos chunk = new ChunkPos(cx, cz);
				if (!standing(level, chunk, placed)) {
					build(level, chunk, placed, Blk.of(copy.rock().getFirst()), copy.floats(), seed);
				}
			}
		}
		return whole;
	}

	/** Whether most of the place's floor in a chunk is there, from a sample of its columns. */
	private static boolean standing(net.minecraft.server.level.ServerLevel level, ChunkPos chunk, Placed placed) {
		StructureSpec spec = placed.spec();
		int seen = 0, there = 0;
		for (int sx = 1; sx < spec.sizeX(); sx += 3) {
			for (int sz = 1; sz < spec.sizeZ(); sz += 3) {
				BlockPos pos = placed.at(sx, 0, sz);
				if (!in(chunk, pos)) {
					continue;
				}
				for (int sy = 0; sy < spec.sizeY(); sy++) {
					BlockState want = spec.state(sx, sy, sz);
					if (!want.isAir()) {
						seen++;
						there += level.getBlockState(placed.at(sx, sy, sz)).is(want.getBlock()) ? 1 : 0;
						break;
					}
				}
			}
		}
		return there * 2 >= seen;
	}

	private Placed place(String key, String name, StructureSpec spec, int middleX, int middleZ, int rotation, int sink, List<String> guards) {
		int x = middleX - Placer.width(spec, rotation) / 2, z = middleZ - Placer.depth(spec, rotation) / 2;
		int w = Placer.width(spec, rotation), d = Placer.depth(spec, rotation), sum = 0, count = 0;
		for (int i = 0; i <= 4; i++) {
			for (int j = 0; j <= 4; j++) {
				sum += height(x + w * i / 4, z + d * j / 4);
				count++;
			}
		}
		int y = copy.level(Math.max(Math.round(sum / (float) count), copy.floats() ? Integer.MIN_VALUE : land.seaLevel())) - sink;
		return new Placed(key, name, spec, x, y, z, rotation, sink, guards);
	}

	/** The structure of one cell. Where it would stand on the ground of a neighbour's, the one with the lower draw stays and the other is left out. */
	private List<Placed> cell(int cx, int cz) {
		return cells.computeIfAbsent((long) cx << 32 | cz & 0xFFFFFFFFL, key -> {
			List<Placed> own = drawn(cx, cz);
			if (layout == 1) {
				return own;
			}
			for (int dx = -1; dx <= 1 && !own.isEmpty(); dx++) {
				for (int dz = -1; dz <= 1 && !own.isEmpty(); dz++) {
					if ((dx != 0 || dz != 0) && Noise.hash(seed, cx + dx, cz + dz, 88) < Noise.hash(seed, cx, cz, 88)) {
						Placed mine = own.getFirst();
						own = drawn(cx + dx, cz + dz).stream().anyMatch(other -> meet(mine, other)) ? List.of() : own;
					}
				}
			}
			for (Placed mine : own) {
				if (bossPlaces.stream().anyMatch(other -> meet(mine, other)) || once.stream().anyMatch(other -> meet(mine, other)) || works != null && meet(mine, works)) {
					return List.of();
				}
			}
			return own;
		});
	}

	/** Whether two structures want the same ground, with two blocks between them. */
	private static boolean meet(Placed a, Placed b) {
		return a.x() < b.x() + b.width() + 2 && b.x() < a.x() + a.width() + 2 && a.z() < b.z() + b.depth() + 2 && b.z() < a.z() + a.depth() + 2
			&& a.y() < b.y() + b.spec().sizeY() && b.y() < a.y() + a.spec().sizeY();
	}

	/** What a cell would hold if it had no neighbours. */
	private List<Placed> drawn(int cx, int cz) {
		return drawn.computeIfAbsent((long) cx << 32 | cz & 0xFFFFFFFFL, key -> {
			int size = copy.siteSpacing();
			long hash = Noise.hash(seed, cx, cz, 88);
			double total = 0;
			for (Copy.Site site : copy.sites()) {
				total += site.weight();
			}
			if (total <= 0) {
				return List.of();
			}
			double roll = Noise.unit(Noise.mix(hash + 1)) * total;
			Copy.Site site = copy.sites().getLast();
			for (Copy.Site each : copy.sites()) {
				if ((roll -= each.weight()) < 0) {
					site = each;
					break;
				}
			}
			StructureSpec spec = StructureSpec.load(site.spec());
			if (spec == null) {
				return List.of();
			}
			// A few tries in the cell, and the one on the most level ground is taken.
			int half = Math.max(spec.sizeX(), spec.sizeZ()) / 2;
			List<Spot> tries = new ArrayList<>();
			for (int i = 0; i < (layout > 1 ? 10 : 4); i++) {
				int x = (int) ((cx + 0.2 + 0.6 * Noise.unit(Noise.mix(hash + 10 + i))) * size), z = (int) ((cz + 0.2 + 0.6 * Noise.unit(Noise.mix(hash + 20 + i))) * size);
				tries.add(new Spot(x, z, steep(x, z, half) + (height(x, z) < land.seaLevel() && !copy.floats() ? 100 : 0) + land.minds(x, z, half)));
			}
			Spot spot = levelest(tries, half);
			int bestX = spot.x(), bestZ = spot.z();
			double best = spot.score();
			int siteX = bestX, siteZ = bestZ;
			if (best >= 100 || close(bestX, bestZ, arrival.getX(), arrival.getZ(), CLEAR)
				|| SetPiece.anyMeets(land.pieces(), bestX - half, bestZ - half, bestX + half, bestZ + half, 8)
				|| bossPlaces.stream().anyMatch(boss -> close(siteX, siteZ, boss.middleX(), boss.middleZ(), CLEAR + 60))
				|| once.stream().anyMatch(one -> close(siteX, siteZ, one.middleX(), one.middleZ(), CLEAR))) {
				return List.of();
			}
			int rotation = (int) (Noise.unit(Noise.mix(hash + 3)) * 4);
			return List.of(place(cx + "," + cz, site.name(), spec, bestX, bestZ, rotation, site.sink(), site.guards()));
		});
	}

	private static boolean close(int x, int z, int otherX, int otherZ, int range) {
		return Math.abs(x - otherX) < range && Math.abs(z - otherZ) < range;
	}

	/** Every structure whose middle is within {@code range} blocks of a spot. */
	public List<Placed> near(int x, int z, int range) {
		List<Placed> found = new ArrayList<>();
		int size = copy.siteSpacing();
		for (int cx = Math.floorDiv(x - range, size); cx <= Math.floorDiv(x + range, size); cx++) {
			for (int cz = Math.floorDiv(z - range, size); cz <= Math.floorDiv(z + range, size); cz++) {
				found.addAll(cell(cx, cz));
			}
		}
		found.addAll(bossPlaces);
		found.addAll(once);
		if (works != null) {
			found.add(works);
		}
		found.removeIf(placed -> Math.hypot(placed.middleX() - x, placed.middleZ() - z) > range);
		return found;
	}

	/** What works the land of one chunk to meet the structures near it, or null where it stays as it was. */
	@Nullable Banks banks(ChunkPos chunk) {
		if (copy.floats()) {
			return null;
		}
		List<Placed> near = near(chunk.getMiddleBlockX(), chunk.getMiddleBlockZ(), REACH * 16);
		near.removeIf(placed -> laid.contains(placed.key()) || !crosses(chunk, placed, Banks.REACH));
		return near.isEmpty() ? null : new Banks(near, land, seed);
	}

	/** Tells for the columns of one chunk whether a structure stands on them or right beside them, so that nothing should grow there. */
	Dresser.Taken taken(ChunkPos chunk) {
		List<Placed> near = near(chunk.getMiddleBlockX(), chunk.getMiddleBlockZ(), REACH * 16);
		near.removeIf(placed -> !crosses(chunk, placed, Dresser.REACH));
		return new Dresser.Taken() {
			@Override
			public boolean at(int x, int z) {
				for (Placed placed : near) {
					int[] cell = Placer.unturn(placed.spec(), placed.rotation(), x - placed.x(), z - placed.z());
					if (Banks.field(placed).at(cell[0], cell[1]) <= 2) {
						return true;
					}
				}
				return false;
			}

			@Override
			public boolean any() {
				return !near.isEmpty();
			}

			@Override
			public int under(int x, int z) {
				return top(x, z, false);
			}

			@Override
			public int over(int x, int z) {
				return top(x, z, true);
			}

			/** The highest block of a place on a column, or how high its air goes: to the top of its drawing and at least {@link #AIR} blocks. */
			private int top(int x, int z, boolean air) {
				int top = Integer.MIN_VALUE;
				for (Placed placed : near) {
					int dx = x - placed.x(), dz = z - placed.z();
					if (dx < 0 || dz < 0 || dx >= placed.width() || dz >= placed.depth()) {
						continue;
					}
					int[] cell = Placer.unturn(placed.spec(), placed.rotation(), dx, dz);
					int highest = placed.spec().highest(cell[0], cell[1]);
					if (highest >= 0) {
						top = Math.max(top, placed.y() + (air ? Math.max(placed.spec().sizeY() - 1, highest + AIR) : highest));
					}
				}
				return top;
			}

			@Override
			public boolean close(int x, int z, int range) {
				for (Placed placed : CopySites.this.near(x, z, range + REACH * 16)) {
					int[] cell = Placer.unturn(placed.spec(), placed.rotation(), x - placed.x(), z - placed.z());
					if (Banks.field(placed).at(cell[0], cell[1]) <= range) {
						return true;
					}
				}
				return false;
			}
		};
	}

	/** Builds the part of every structure that crosses this chunk. */
	void build(WorldGenLevel level, ChunkPos chunk) {
		for (Placed placed : near(chunk.getMiddleBlockX(), chunk.getMiddleBlockZ(), REACH * 16)) {
			if (!crosses(chunk, placed, 0)) {
				continue;
			}
			try {
				build(level, chunk, placed, Blk.of(copy.rock().getFirst()), copy.floats(), seed);
			} catch (RuntimeException error) {
				CivilCraft.LOGGER.error("Could not build {} in {}", placed.spec().id(), copy.path(), error);
			}
		}
	}

	/** Whether a structure with {@code margin} blocks round it has a part in a chunk. */
	private static boolean crosses(ChunkPos chunk, Placed placed, int margin) {
		return placed.x() - margin <= chunk.getMaxBlockX() && placed.z() - margin <= chunk.getMaxBlockZ()
			&& placed.x() + placed.width() + margin > chunk.getMinBlockX() && placed.z() + placed.depth() + margin > chunk.getMinBlockZ();
	}

	/** Builds what of one structure lies in one chunk, with {@code fill} under it down to the ground unless it may hang in the air. */
	static void build(WorldGenLevel level, ChunkPos chunk, Placed placed, BlockState fill, boolean floats, long seed) {
		StructureSpec spec = placed.spec();
		Rotation turn = Placer.rotation(placed.rotation());
		BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
		List<BlockPos> joins = new ArrayList<>();
		for (int sx = 0; sx < spec.sizeX(); sx++) {
			for (int sz = 0; sz < spec.sizeZ(); sz++) {
				int[] turned = Placer.turn(spec, placed.rotation(), sx, sz);
				int x = placed.x() + turned[0], z = placed.z() + turned[1];
				if (x >> 4 != chunk.x() || z >> 4 != chunk.z()) {
					continue;
				}
				int lowest = spec.lowest(sx, sz);
				if (lowest < 0) {
					// A column with nothing in it is left as the ground was.
					continue;
				}
				for (int sy = lowest; sy < spec.sizeY(); sy++) {
					level.setBlock(at.set(x, placed.y() + sy, z), spec.state(sx, sy, sz).rotate(turn), Joins.FLAGS);
					if (spec.joins(sx, sy, sz)) {
						joins.add(at.immutable());
					}
				}
				if (Banks.footed(lowest, Math.max(0, placed.sink())) && !floats) {
					// Nothing hangs in the air over a slope: its footing goes down to the ground.
					for (int y = placed.y() + lowest - 1, n = 0; n < FOUNDATION && y > level.getMinY(); y--, n++) {
						if (level.getBlockState(at.set(x, y, z)).isSolid()) {
							break;
						}
						level.setBlock(at, fill, Block.UPDATE_CLIENTS);
					}
				}
			}
		}
		// A neighbour in a chunk that is not built yet is read from the spec, so a fence on a chunk line joins up the same.
		for (BlockPos pos : joins) {
			BlockState now = level.getBlockState(pos);
			BlockState joined = Joins.join(now, level, pos, next -> around(level, placed, next));
			if (joined != now) {
				level.setBlock(pos, joined, Joins.FLAGS);
			}
		}
		furnish(level, chunk, placed, turn, seed);
	}

	/** What stands at a spot once the structure is built: its own block from the lowest of a column up, or else the world's. */
	private static BlockState around(WorldGenLevel level, Placed placed, BlockPos pos) {
		StructureSpec spec = placed.spec();
		int dx = pos.getX() - placed.x(), dz = pos.getZ() - placed.z(), sy = pos.getY() - placed.y();
		if (dx >= 0 && dz >= 0 && dx < placed.width() && dz < placed.depth() && sy >= 0 && sy < spec.sizeY()) {
			int[] cell = Placer.unturn(spec, placed.rotation(), dx, dz);
			int lowest = spec.lowest(cell[0], cell[1]);
			if (lowest >= 0 && sy >= lowest) {
				return spec.state(cell[0], sy, cell[1]).rotate(Placer.rotation(placed.rotation()));
			}
		}
		return level.getBlockState(pos);
	}

	private static boolean in(ChunkPos chunk, BlockPos pos) {
		return pos.getX() >> 4 == chunk.x() && pos.getZ() >> 4 == chunk.z();
	}

	private static void furnish(WorldGenLevel level, ChunkPos chunk, Placed placed, Rotation turn, long seed) {
		StructureSpec spec = placed.spec();
		RandomSource random = RandomSource.create(Noise.hash(seed, placed.x(), placed.z(), chunk.x() * 31L + chunk.z()));
		for (StructureSpec.LootMarker marker : spec.loot()) {
			BlockPos pos = placed.at(marker.x(), marker.y(), marker.z());
			if (!in(chunk, pos)) {
				continue;
			}
			Direction facing = facing(marker.facing(), turn);
			level.setBlock(pos, marker.kind().equals("barrel") ? Blocks.BARREL.defaultBlockState().setValue(BlockStateProperties.FACING, facing)
				: Blocks.CHEST.defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, facing), Block.UPDATE_CLIENTS);
			if (level.getBlockEntity(pos) instanceof Container container) {
				SiteLoot.fill(container, spec.id(), marker.table(), random);
			}
		}
		for (StructureSpec.NoteMarker note : spec.notes()) {
			BlockPos pos = placed.at(note.x(), note.y(), note.z());
			if (!in(chunk, pos)) {
				continue;
			}
			Notes.put(level, pos, note, turn);
		}
		for (StructureSpec.StandMarker marker : spec.stands()) {
			BlockPos pos = placed.at(marker.x(), marker.y(), marker.z());
			if (!in(chunk, pos)) {
				continue;
			}
			ArmorStand stand = new ArmorStand(EntityTypes.ARMOR_STAND, level.getLevel());
			stand.setPos(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5);
			stand.setYRot(marker.yaw() + 90 * placed.rotation());
			stand.setPermanentlyInvulnerable(true);
			stand.setShowArms(true);
			stand.setNoBasePlate(true);
			// Stands go up bare: the copy kept the frame and forgot what hung on it. Its armour is made from what is dug here.
			level.addFreshEntity(stand);
		}
	}

	private static Direction facing(String name, Rotation turn) {
		Direction named = Direction.byName(name);
		return turn.rotate(named == null || !named.getAxis().isHorizontal() ? Direction.NORTH : named);
	}
}
