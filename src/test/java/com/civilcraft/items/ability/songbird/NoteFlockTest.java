package com.civilcraft.items.ability.songbird;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.ability.songbird.NoteFlock.Note;
import java.util.HashSet;
import java.util.List;
import java.util.Random;
import java.util.Set;
import org.junit.jupiter.api.Test;

class NoteFlockTest {
	private static boolean oneOf(int rgb, int[] palette) {
		for (int each : palette) {
			if (each == rgb) {
				return true;
			}
		}
		return false;
	}

	@Test
	void everyRingHasAFewNotesInTheWrongColourAndTheRestInTheRightOnes() {
		for (long seed = 0; seed < 200; seed++) {
			List<Note> ring = NoteFlock.ring(new Random(seed), 10, 2, 2);
			assertEquals(10, ring.size());
			long wrong = ring.stream().filter(Note::wrong).count();
			assertTrue(wrong >= 1 && wrong <= 3, "seed " + seed + ": " + wrong);
			for (Note note : ring) {
				assertTrue(oneOf(note.rgb(), note.wrong() ? NoteFlock.WRONG : NoteFlock.RIGHT), "seed " + seed);
			}
		}
	}

	@Test
	void aSmallFlockHasNoWrongOnesToMakeItLookLikeAMistake() {
		assertTrue(NoteFlock.ring(new Random(3), 4, 2, 2).stream().noneMatch(Note::wrong));
	}

	@Test
	void notesDifferInSizeTimingAndSprite() {
		List<Note> ring = NoteFlock.ring(new Random(11), 12, 2.4, 2);
		Set<Float> sizes = new HashSet<>();
		Set<Integer> delays = new HashSet<>();
		Set<Integer> lives = new HashSet<>();
		Set<String> sprites = new HashSet<>();
		for (Note note : ring) {
			sizes.add(note.size());
			delays.add(note.delay());
			lives.add(note.life());
			sprites.add(note.sprite());
			assertTrue(note.size() >= 0.3f && note.size() <= 0.85f, "size " + note.size());
			assertTrue(note.life() >= 16 && note.life() <= 34);
		}
		assertTrue(sizes.size() >= 8, "sizes " + sizes);
		assertTrue(delays.size() >= 3);
		assertTrue(lives.size() >= 5);
		assertTrue(sprites.size() >= 3, "sprites " + sprites);
	}

	@Test
	void theRingIsNeverAnEvenSpreadOfAngles() {
		List<Note> ring = NoteFlock.ring(new Random(5), 8, 2, 2);
		double[] gaps = new double[ring.size()];
		for (int i = 0; i < ring.size(); i++) {
			Note a = ring.get(i);
			Note b = ring.get((i + 1) % ring.size());
			double gap = Math.atan2(b.z(), b.x()) - Math.atan2(a.z(), a.x());
			gaps[i] = (gap + 4 * Math.PI) % (2 * Math.PI);
		}
		double min = Double.MAX_VALUE;
		double max = 0;
		for (double gap : gaps) {
			min = Math.min(min, gap);
			max = Math.max(max, gap);
		}
		assertTrue(max - min > 0.15, "gaps " + min + " to " + max);
	}

	@Test
	void sameSeedSameFlockAndAnotherSeedAnother() {
		assertEquals(NoteFlock.ring(new Random(9), 9, 2, 2), NoteFlock.ring(new Random(9), 9, 2, 2));
		assertFalse(NoteFlock.ring(new Random(9), 9, 2, 2).equals(NoteFlock.ring(new Random(10), 9, 2, 2)));
	}

	@Test
	void aSingleNoteGoesTheWayItWasToldAndCanBeWrong() {
		Note up = NoteFlock.one(new Random(1), 1.5, false);
		Note down = NoteFlock.one(new Random(1), -0.9, true);
		assertTrue(up.driftY() > 0 && down.driftY() < 0);
		assertTrue(down.wrong() && oneOf(down.rgb(), NoteFlock.WRONG));
		assertFalse(up.wrong());
	}

	@Test
	void everySpriteNamedHasADrawing() {
		for (Note note : NoteFlock.ring(new Random(2), 200, 2, 2)) {
			assertTrue(com.civilcraft.vfx.Fx.SPRITES.contains(note.sprite()), note.sprite());
		}
	}

	/** Draws the flock as the server animates it, side on, in frames. Pictures for a person to look at: build/sheets. */
	@Test
	void drawsTheLaunchAndTheSlamAsFrameStrips() throws java.io.IOException {
		strip("songbird_launch_strip.png", NoteFlock.ring(new Random(21), 10, 2.2, 2.6), new int[] {1, 3, 5, 8, 12, 17, 23, 30});
		strip("songbird_slam_strip.png", NoteFlock.ring(new Random(4), 9, 3.4, 1.6), new int[] {1, 3, 5, 8, 12, 17, 23, 30});
	}

	private static void strip(String name, List<Note> notes, int[] frames) throws java.io.IOException {
		int cell = 220;
		double scale = 52;
		var image = new java.awt.image.BufferedImage(cell * frames.length, cell, java.awt.image.BufferedImage.TYPE_INT_ARGB);
		var g = image.createGraphics();
		g.setColor(new java.awt.Color(34, 38, 52));
		g.fillRect(0, 0, image.getWidth(), image.getHeight());
		for (int f = 0; f < frames.length; f++) {
			int left = f * cell;
			g.setColor(new java.awt.Color(150, 156, 140));
			g.drawLine(left + 10, cell - 40, left + cell - 10, cell - 40);
			g.setColor(java.awt.Color.WHITE);
			g.drawString("tick " + frames[f], left + 6, 14);
			for (Note note : notes) {
				int at = frames[f] - 1 - note.delay();
				if (at < 0) {
					continue;
				}
				NoteFlock.Pose from = NoteFlock.birth(note);
				int into = at;
				NoteFlock.Pose pose = from;
				for (int stage = 0; stage < 3; stage++) {
					int span = NoteFlock.ticks(note, stage);
					NoteFlock.Pose to = NoteFlock.stage(note, stage);
					if (into <= span) {
						double k = into / (double) span;
						pose = new NoteFlock.Pose(from.x() + (to.x() - from.x()) * k, from.y() + (to.y() - from.y()) * k, 0, 0, (float) (from.size() + (to.size() - from.size()) * k));
						break;
					}
					into -= span;
					from = to;
					pose = to;
				}
				java.awt.image.BufferedImage sprite = javax.imageio.ImageIO.read(java.nio.file.Path.of("src/main/resources/assets/civilcraft/textures/item/fx/" + note.sprite() + ".png").toFile());
				int px = (int) Math.round(pose.size() * scale);
				if (px < 2) {
					continue;
				}
				boolean dim = at > NoteFlock.ticks(note, 0) + NoteFlock.ticks(note, 1);
				int rgb = note.rgb();
				double tint = dim ? 0.6 : 1;
				var tinted = new java.awt.image.BufferedImage(sprite.getWidth(), sprite.getHeight(), java.awt.image.BufferedImage.TYPE_INT_ARGB);
				for (int y = 0; y < sprite.getHeight(); y++) {
					for (int x = 0; x < sprite.getWidth(); x++) {
						int argb = sprite.getRGB(x, y);
						int grey = argb & 0xFF;
						int r = (int) (((rgb >> 16) & 0xFF) * grey / 255.0 * tint);
						int gr = (int) (((rgb >> 8) & 0xFF) * grey / 255.0 * tint);
						int b = (int) ((rgb & 0xFF) * grey / 255.0 * tint);
						tinted.setRGB(x, y, argb & 0xFF000000 | r << 16 | gr << 8 | b);
					}
				}
				int cx = left + cell / 2 + (int) Math.round(pose.x() * scale);
				int cy = cell - 40 - (int) Math.round(pose.y() * scale);
				g.drawImage(tinted, cx - px / 2, cy - px / 2, px, px, null);
			}
		}
		g.dispose();
		java.nio.file.Files.createDirectories(java.nio.file.Path.of("build/sheets"));
		javax.imageio.ImageIO.write(image, "png", java.nio.file.Path.of("build/sheets/" + name).toFile());
	}
}
