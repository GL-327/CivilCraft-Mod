package com.civilcraft.items.ability.songbird;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/**
 * A handful of musical notes that are none of them alike: what they look like, how big, where they start, which way they
 * wander and when. Nothing of the world is in here, so what is drawn can be tested.
 */
public final class NoteFlock {
	/** One note. Offsets are blocks from the middle of the flock and the roll is degrees. */
	public record Note(String sprite, int rgb, float size, int delay, int life, double x, double y, double z, double driftX, double driftY, double driftZ,
		float roll, boolean wrong) {
	}

	/** Where a note is and how big it is, with its roll in degrees. */
	public record Pose(double x, double y, double z, float roll, float size) {
	}

	/** Bone, amber, steel and brass: the colours of the thing it is drawn from. */
	static final int[] RIGHT = {0xE9DFC0, 0xEBB45A, 0xB9C6D6, 0xD0A24A};
	/** A sour green, a dull red, a muddy violet and a pink that nobody chose. They are meant to be a little off. */
	static final int[] WRONG = {0x78A66E, 0xB4535B, 0x8F72B8, 0xD98BA9};
	private static final String[] SPRITES = {"note_quaver", "note_quaver", "note_crotchet", "note_crotchet", "note_pair", "note_sharp"};

	private NoteFlock() {
	}

	/**
	 * {@code count} notes in a ring of {@code radius} that drift out and up by {@code rise}. From five notes up at least one,
	 * and about one in five, is the wrong colour.
	 */
	public static List<Note> ring(Random random, int count, double radius, double rise) {
		List<Note> out = new ArrayList<>(count);
		int wrong = count < 5 ? 0 : Math.max(1, (int) Math.round(count * 0.18));
		boolean[] off = new boolean[count];
		for (int placed = 0; placed < wrong; ) {
			int at = random.nextInt(count);
			if (!off[at]) {
				off[at] = true;
				placed++;
			}
		}
		double first = random.nextDouble() * Math.PI * 2;
		for (int i = 0; i < count; i++) {
			// Spread round the ring, but never evenly.
			double turn = first + (i + random.nextDouble() * 0.7 - 0.35) * Math.PI * 2 / count;
			double reach = radius * (0.55 + random.nextDouble() * 0.6);
			double sx = Math.cos(turn);
			double sz = Math.sin(turn);
			int[] palette = off[i] ? WRONG : RIGHT;
			float size = (float) (0.3 + Math.abs(random.nextGaussian()) * 0.16 + random.nextDouble() * 0.12);
			out.add(new Note(SPRITES[random.nextInt(SPRITES.length)], palette[random.nextInt(palette.length)], Math.min(0.85f, size),
				random.nextInt(6), 16 + random.nextInt(19),
				sx * radius * 0.25, random.nextDouble() * 0.5, sz * radius * 0.25,
				sx * reach + random.nextGaussian() * 0.25, rise * (0.45 + random.nextDouble() * 0.8), sz * reach + random.nextGaussian() * 0.25,
				(float) (random.nextGaussian() * 18), off[i]));
		}
		return out;
	}

	/** One note on its own, drifting up and a little to one side. */
	public static Note one(Random random, double rise, boolean wrong) {
		int[] palette = wrong ? WRONG : RIGHT;
		return new Note(SPRITES[random.nextInt(SPRITES.length)], palette[random.nextInt(palette.length)], (float) (0.28 + random.nextDouble() * 0.3),
			0, 14 + random.nextInt(12), random.nextGaussian() * 0.25, random.nextDouble() * 0.4, random.nextGaussian() * 0.25,
			random.nextGaussian() * 0.5, rise * (0.6 + random.nextDouble() * 0.6), random.nextGaussian() * 0.5, (float) (random.nextGaussian() * 20), wrong);
	}

	/** A note's life in three stages: it jumps out (0), wanders (1) and goes small (2). This is where it is at the end of each one. */
	public static Pose stage(Note note, int stage) {
		return switch (stage) {
			case 0 -> pose(note, 0.5, 0.45, 0, note.size());
			case 1 -> pose(note, 1, 1, note.roll() * 0.6f, note.size() * 0.9f);
			default -> pose(note, 1.1, 1.2, note.roll(), note.size() * 0.05f);
		};
	}

	/** Ticks the note spends getting to the end of a stage. */
	public static int ticks(Note note, int stage) {
		int out = Math.max(2, note.life() / 4);
		int drift = note.life() / 2;
		return switch (stage) {
			case 0 -> out;
			case 1 -> drift;
			default -> Math.max(2, note.life() - out - drift);
		};
	}

	/** Where the note starts, tiny, at its own offset. */
	public static Pose birth(Note note) {
		return new Pose(note.x(), note.y(), note.z(), 0, note.size() * 0.2f);
	}

	private static Pose pose(Note note, double along, double up, float roll, float size) {
		return new Pose(note.x() + note.driftX() * along, note.y() + note.driftY() * up, note.z() + note.driftZ() * along, note.roll() + roll, size);
	}
}
