package com.civilcraft.world.copies;

import com.civilcraft.mobs.MobType;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Land;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * One copy people can go to. Each has a file of its own that says what its ground is, what grows and lives there, what can be
 * dug and made and what waits at its way down. Everything a copy registers is registered once, as the game starts, in
 * {@link #content}; its ground is made later, when the world seed is known.
 */
public abstract class Copy {
	/** A block of rock that holds something. {@code veins} is for each chunk and a fraction is a chance of one more. */
	public record Ore(String id, String name, int minY, int maxY, double veins, int size, int tier) {
		public String rawId() {
			return "raw_" + id;
		}

		public String pureId() {
			return "pure_" + id;
		}

		public String blockId() {
			return id + "_ore";
		}
	}

	/** Something that stands in this copy again and again. {@code weight} is how often it is picked over the others. */
	public record Site(String spec, String name, double weight, int sink, List<String> guards) {
	}

	/** A creature of this copy and how often it is picked. */
	public record Local(MobType type, int weight) {
	}

	/** How it is written: {@code B3}, {@code 103.5} or {@code Bottom}. */
	public final String label;
	/** How deep along its line it is, which is how strong everything there is. A copy off the lines borrows a letter's strength. */
	public final Letter letter;
	/** Which line it is on, 1 to 12, or 0 for the Bottom and for a copy filed off the lines. */
	public final int line;
	public final String name;
	/** The colour of its name, its gateway and its boss bar. */
	public final int colour;

	private final List<Ore> ores = new ArrayList<>();
	private final List<Site> sites = new ArrayList<>();
	private final List<Local> locals = new ArrayList<>();
	private @Nullable MobType hunter;
	private int index = -1;

	/**
	 * A copy on a line: {@code super(Letter.B, 3, "Dry Sea", 0xD8D0B8)} is B3. The Bottom is {@code super(Letter.BOTTOM, 0, ...)}.
	 */
	protected Copy(Letter letter, int line, String name, int colour) {
		if (letter == Letter.BOTTOM ? line != 0 : line < 1 || line > LINES) {
			throw new IllegalArgumentException(name + " is on no line there is: " + letter + line);
		}
		this.label = letter == Letter.BOTTOM ? letter.written() : letter.name() + line;
		this.letter = letter;
		this.line = line;
		this.name = name;
		this.colour = colour;
	}

	/**
	 * A copy filed off the lines under a label with a point in it, such as {@code 103.5}, as strong as the copies of
	 * {@code strength}. It is never next on any line and nothing counts it.
	 */
	protected Copy(String label, Letter strength, String name, int colour) {
		if (!label.contains(".") || strength == Letter.BOTTOM) {
			throw new IllegalArgumentException(name + " is off the lines, so its label needs a point in it and its strength a letter: " + label);
		}
		this.label = label;
		this.letter = strength;
		this.line = 0;
		this.name = name;
		this.colour = colour;
	}

	/** How many lines there are. */
	public static final int LINES = 12;
	/**
	 * Lines 1 to this one started from things in the first copy, and every copy of a letter on them opens the next section. The
	 * lines after it are the great copies: each opens with its section and holds nothing up.
	 */
	public static final int FIRST_LINES = 10;

	/** Whether it is on one of the great lines, 11 and 12, which sit beside the others and open nothing. */
	public final boolean great() {
		return line > FIRST_LINES;
	}

	/** One line of paperwork: what the void got hold of when this copy was poured. Written as the thing, such as {@code one breath, contractor not named}. */
	public abstract String subject();

	/** The subject as the file has it: {@code Copy C-10. Subject: one breath, contractor not named.} */
	public final String paperwork() {
		String filed = uncounted() || letter == Letter.BOTTOM ? label : letter.name() + "-" + line;
		return (letter == Letter.BOTTOM && line == 0 ? "The Bottom" : "Copy " + filed) + ". Subject: " + subject() + ".";
	}

	/**
	 * Where the subject stands, to be found. By default the zone {@code subject} of the copy's own structure for it, or of a set
	 * piece, or else the copy's first kind of structure nearest a spot picked from the seed, or null when the copy has no structures.
	 */
	public @Nullable BlockPos subjectSite(CopySites sites) {
		CopySites.Placed placed = sites.standing(subjectPlace());
		BlockPos piece = sites.pieceZone("subject");
		return placed != null ? placed.zone("subject") : piece != null ? piece : sites.plainSubject();
	}

	/**
	 * The thin point: where the next copy on this line took its subject from. Every copy has exactly one. By default the zone
	 * {@code thin} of its own structure or of a set piece, or else a spot on open ground picked from the seed 320 to 440 blocks
	 * from the way in.
	 */
	public BlockPos thinPointSite(CopySites sites) {
		CopySites.Placed placed = sites.standing(thinPointPlace());
		BlockPos piece = sites.pieceZone("thin");
		return placed != null ? placed.zone("thin") : piece != null ? piece : sites.plainThinPoint();
	}

	/**
	 * The post MFLUX left here. By default the zone {@code post} of its own structure or of a set piece, or else one of the copy's
	 * own structures near the way in, or null when it has none.
	 */
	public @Nullable BlockPos postSite(CopySites sites) {
		CopySites.Placed placed = sites.standing(postPlace());
		BlockPos piece = sites.pieceZone("post");
		return placed != null ? placed.zone("post") : piece != null ? piece : sites.plainPost();
	}

	/**
	 * A structure that stands once, round the subject: about 260 blocks out the other way from the thin point. Its zone
	 * {@code subject} is where the subject is. Null for none, when the subject is found in one of the copy's usual structures.
	 */
	public @Nullable String subjectPlace() {
		return null;
	}

	/** A structure that stands once on the thin point. Its zone {@code thin} is the hole itself. Null for open ground. */
	public @Nullable String thinPointPlace() {
		return null;
	}

	/** A structure that stands once as the post, about 160 blocks out. Its zone {@code post} is the camp. Null for one of the usual structures. */
	public @Nullable String postPlace() {
		return null;
	}

	/**
	 * A structure that stands once with its middle at a set spot, turned {@code rotation} quarters and dug in {@code sink} blocks. One whose
	 * ground is {@code laid} stands on a floor its copy has made for it, a quay or a square, and no earth is banked up round it.
	 */
	public record Stand(String spec, int x, int z, int rotation, int sink, boolean laid) {
		public Stand(String spec, int x, int z, int rotation, int sink) {
			this(spec, x, z, rotation, sink, false);
		}

		public Stand(String spec, int x, int z, int rotation) {
			this(spec, x, z, rotation, 0);
		}
	}

	/** Structures that stand once at set spots, for a small copy laid out by hand. Find one again with {@link CopySites#standing}. */
	public List<Stand> stands() {
		return List.of();
	}

	/** Blocks, ores, gear and creatures. Called once, before any world is loaded. */
	protected abstract void content(Kit kit);

	public abstract Land land(long seed, Ground original);

	/** Its biomes in the order {@link Land#biome} counts them. Each is {@code worldgen/biome/copies/<files>/<name>.json}, with {@link #files()}. */
	public abstract List<String> biomes();

	/** The fight that holds its way down, or null where nothing means harm. */
	public abstract @Nullable CopyBoss boss(ServerLevel level, Vec3 centre, int participants);

	/** A folder of biomes that stand in for the original world's, each under the same name, or nothing when the original's own are kept. */
	public String twins() {
		return "";
	}

	/** The structure the boss lives in, or nothing when there is no boss. Its zone {@code boss} is where the fight starts and {@code tunnel} where the way down is. */
	public abstract String bossPlace();

	/** One line for someone who walks in for the first time. */
	public abstract String arrival();

	/** Blocks that ore can form in. */
	public abstract List<String> rock();

	/** Whether the original world's own villages and mines stand here too. */
	public boolean originalStructures() {
		return false;
	}

	/** Whether the original world is read the wrong way round. */
	public boolean mirrored() {
		return false;
	}

	/** How many times faster than the original the copy runs through the original's biomes. */
	public int biomePace() {
		return 1;
	}

	/** Blocks between the middles of two structures, about. */
	public int siteSpacing() {
		return 240;
	}

	/** Whether structures may hang over nothing here and need no ground under them. */
	public boolean floats() {
		return false;
	}

	/** How near to somebody its creatures step up, in blocks. */
	public double nearest() {
		return 18;
	}

	/** How far from somebody they step up at most. */
	public double furthest() {
		return 42;
	}

	/** How far round the way in none of them steps up, so nobody is met at the door. */
	public double calm() {
		return 24;
	}

	/** How many of them there are round one person. */
	public int crowd() {
		return 9 + (int) Math.round(9 * depth());
	}

	/** Moves the height a structure would stand at, for a copy whose ground comes in steps. */
	public int level(int y) {
		return y;
	}

	/**
	 * How many times the copy made the boss's place. The copying took the place that holds the way down more than once, with the
	 * same thing to wake in each. One where the place can only stand in one spot.
	 */
	public int bossRooms() {
		return 4;
	}

	/** Boss's places that stand at set spots, on top of the ones the copying put round the arrival. The end of something long is one. */
	public List<Stand> bossStands() {
		return List.of();
	}

	/** How deep the boss's place is dug in. */
	public int bossSink() {
		return 0;
	}

	/** Anything the place does to whoever is in it, once a second for each person there. */
	public void breathe(net.minecraft.server.level.ServerPlayer player, ServerLevel level) {
	}

	/** Keeps what is only drawn for people going for somebody who looks on without taking part, once a second. */
	public void beheld(net.minecraft.server.level.ServerPlayer spectator, ServerLevel level) {
	}

	final void ore(Ore ore) {
		ores.add(ore);
	}

	protected final void site(String spec, String siteName, double weight, String... guards) {
		sites.add(new Site(spec, siteName, weight, 0, List.of(guards)));
	}

	/** A site dug {@code sink} blocks into the ground. */
	protected final void sunk(String spec, String siteName, double weight, int sink, String... guards) {
		sites.add(new Site(spec, siteName, weight, sink, List.of(guards)));
	}

	protected final void local(MobType type, int weight) {
		locals.add(new Local(type, weight));
	}

	/** What comes after somebody who has stayed too long. */
	protected final void hunter(MobType type) {
		hunter = type;
	}

	public final List<Ore> ores() {
		return ores;
	}

	public final List<Site> sites() {
		return sites;
	}

	public final List<Local> locals() {
		return locals;
	}

	public final @Nullable MobType hunter() {
		return hunter;
	}

	/** {@code copy_b3}, {@code copy_103_5} or {@code copy_bottom}: the world's name. */
	public final String path() {
		return "copy_" + label.toLowerCase(Locale.ROOT).replace('.', '_');
	}

	/**
	 * What its files and its ground are kept under: its biomes, its dimension type, the art and the seed. The thirty copies
	 * that had numbers keep their numbers here so their ground never changes. Everything else goes by its label.
	 */
	public final String files() {
		return Renames.filedAs(label);
	}

	private String part = "";

	final void part(String id) {
		part = id;
	}

	/** What its boss leaves. */
	public final String part() {
		return part;
	}

	final void index(int at) {
		index = at;
	}

	/** Where it comes in {@link Copies#all()}, from 0: by letter, then by line, with the copies off the lines after their letter. */
	public final int index() {
		return index;
	}

	/** Sorts copies by letter, then line. */
	final int order() {
		return letter.ordinal() * 100 + (uncounted() ? 99 : line);
	}

	/** Its letter's depth: about 0 for B and 1 for D, a little below for A and above for what is under D. */
	public final double depth() {
		return letter.depth;
	}

	/** Whether nothing on its line comes after it. */
	public final boolean last() {
		return Copies.next(this) == null;
	}

	/** How warped reality is here, in percent. The same all through the copy. */
	public final int warp() {
		return letter.warp;
	}

	/** The level of what lives here. */
	public final int mobLevel() {
		return letter.mobLevel;
	}

	/** How much stronger what is made here is than gear of the middle of the game. */
	public final double power() {
		return letter.power;
	}

	/** How strong what is made here is. See {@link Letter#made}. */
	public double made() {
		return letter.made;
	}

	/** The gear tier what is made here asks a skill for. */
	public final int tier() {
		return letter.tier;
	}

	/** Its depth on the old scale of 1 to 124, which the odd creatures, caches and work orders count in. */
	public final int reading() {
		return letter.reading;
	}

	/** Off the lines: never next on one and counted by nothing. */
	public final boolean uncounted() {
		return line == 0 && letter != Letter.BOTTOM;
	}

	/** Its colour as text is coloured. */
	public final String tint() {
		return "&#" + String.format("%06X", colour);
	}

	/** {@code Copy B3, Dry Sea}, or only the name for the Bottom. */
	public final String title() {
		return letter == Letter.BOTTOM && line == 0 ? name : "Copy " + label + ", " + name;
	}

	/** Where people come out, once the world is open. */
	public @Nullable BlockPos arrivalHint() {
		return null;
	}
}
