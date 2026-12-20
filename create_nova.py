from pathlib import Path
import json
import struct
import zlib
import colorsys

root = Path("NOVA-Visuals")


def write(path, text):
    file = root / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(text.strip() + "\n", encoding="utf-8")
    print("[NOVA] Created:", path)


# ==========================================
# NOVA VISUALS - MINECRAFT 1.21.11 FABRIC
# ==========================================

write("settings.gradle", """
pluginManagement {
    repositories {
        maven {
            url = 'https://maven.fabricmc.net/'
        }
        gradlePluginPortal()
        mavenCentral()
    }
}

rootProject.name = 'NOVA-Visuals'
""")

write("gradle.properties", """
org.gradle.jvmargs=-Xmx2G
org.gradle.parallel=true
""")

write("build.gradle", """
plugins {
    id 'fabric-loom' version '1.14-SNAPSHOT'
}

version = '0.1.0'
group = 'dev.nova'

base {
    archivesName = 'nova-visuals'
}

repositories {
    mavenCentral()
}

dependencies {
    minecraft "com.mojang:minecraft:1.21.11"
    mappings loom.officialMojangMappings()

    modImplementation "net.fabricmc:fabric-loader:0.18.4"
    modImplementation "net.fabricmc.fabric-api:fabric-api:0.141.3+1.21.11"
}

java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(21)
    }

    withSourcesJar()
}

tasks.withType(JavaCompile).configureEach {
    options.release = 21
    options.encoding = "UTF-8"
}
""")

# ==========================================
# FABRIC MOD INFORMATION
# ==========================================

mod = {
    "schemaVersion": 1,
    "id": "novavisuals",
    "version": "0.1.0",
    "name": "NOVA Visuals",
    "description": "NOVA RGB Visuals for Minecraft",
    "authors": ["NOVA"],
    "license": "MIT",
    "icon": "assets/novavisuals/icon.png",
    "environment": "client",
    "entrypoints": {
        "client": [
            "dev.nova.NovaClient"
        ]
    },
    "depends": {
        "fabricloader": ">=0.18.4",
        "minecraft": "1.21.11",
        "java": ">=21",
        "fabric-api": "*"
    }
}

write(
    "src/main/resources/fabric.mod.json",
    json.dumps(mod, indent=4)
)

# ==========================================
# RGB LOGO GENERATOR
# ==========================================


def chunk(name, data):
    return (
        struct.pack(">I", len(data))
        + name
        + data
        + struct.pack(
            ">I",
            zlib.crc32(name + data) & 0xffffffff
        )
    )


size = 128
pixels = bytearray()

for y in range(size):
    pixels.append(0)

    for x in range(size):

        r, g, b = colorsys.hsv_to_rgb(
            (x + y) / 256,
            0.85,
            1
        )

        logo = (
            (24 <= x <= 39 and 23 <= y <= 104)
            or
            (88 <= x <= 103 and 23 <= y <= 104)
            or
            (
                29 <= x <= 98
                and abs(y - (1.15 * x - 9)) <= 10
            )
        )

        border = (
            x < 4
            or x > 123
            or y < 4
            or y > 123
        )

        if logo or border:
            pixels.extend([
                int(r * 255),
                int(g * 255),
                int(b * 255),
                255
            ])
        else:
            pixels.extend([12, 12, 20, 255])


png = (
    b"\x89PNG\r\n\x1a\n"
    + chunk(
        b"IHDR",
        struct.pack(
            ">IIBBBBB",
            size, size,
            8, 6, 0, 0, 0
        )
    )
    + chunk(
        b"IDAT",
        zlib.compress(bytes(pixels))
    )
    + chunk(b"IEND", b"")
)

icon = (
    root
    / "src/main/resources/assets/novavisuals/icon.png"
)

icon.parent.mkdir(parents=True, exist_ok=True)
icon.write_bytes(png)

# ==========================================
# NOVA CLIENT
# ==========================================

write("src/main/java/dev/nova/NovaClient.java", r"""
package dev.nova;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.fabricmc.fabric.api.event.player.AttackEntityCallback;
import net.fabricmc.loader.api.FabricLoader;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.resources.Identifier;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.EquipmentSlot;

import org.lwjgl.glfw.GLFW;

import java.awt.Color;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Properties;
import java.util.Random;

public class NovaClient implements ClientModInitializer {

    public static final String[] FEATURES = {
        "Hit Particles",
        "Target HUD",
        "Damage Tint",
        "Jump Circles",
        "Trails",
        "Landing Effect",
        "Death Effect",
        "Crosshair",
        "Fireflies",
        "Watermark",
        "ArrayList",
        "Keystrokes",
        "Armor HUD",
        "Potion HUD",
        "Coordinates",
        "Rainbow Border"
    };

    public static final boolean[] enabled =
        new boolean[FEATURES.length];

    public static int rgbSpeed = 5;

    private static final Random random = new Random();

    private static final Path config =
        FabricLoader.getInstance()
            .getConfigDir()
            .resolve("nova-visuals.properties");

    private boolean shiftDown = false;
    private boolean wasGround = false;
    private boolean wasDead = false;
    private boolean initialized = false;

    private static LivingEntity target;
    private static long targetTime;

    public static int rgb(int offset) {

        float hue = (
            (System.currentTimeMillis() % 60000L)
            * rgbSpeed / 15000f
            + offset / 360f
        ) % 1f;

        return Color.HSBtoRGB(
            hue,
            0.82f,
            1.0f
        );
    }

    public static void save() {

        Properties props = new Properties();

        for (int i = 0; i < FEATURES.length; i++) {
            props.setProperty(
                FEATURES[i],
                Boolean.toString(enabled[i])
            );
        }

        props.setProperty(
            "rgbSpeed",
            Integer.toString(rgbSpeed)
        );

        try {
            Files.createDirectories(
                config.getParent()
            );

            try (
                var stream =
                    Files.newOutputStream(config)
            ) {
                props.store(
                    stream,
                    "NOVA Visuals Settings"
                );
            }

        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    private static void load() {

        Properties props = new Properties();

        if (Files.exists(config)) {

            try (
                var stream =
                    Files.newInputStream(config)
            ) {
                props.load(stream);

            } catch (Exception e) {
                e.printStackTrace();
            }
        }

        for (int i = 0; i < FEATURES.length; i++) {

            String defaultValue =
                i == 15 ? "false" : "true";

            enabled[i] = Boolean.parseBoolean(
                props.getProperty(
                    FEATURES[i],
                    defaultValue
                )
            );
        }

        try {

            rgbSpeed = Math.clamp(
                Integer.parseInt(
                    props.getProperty(
                        "rgbSpeed",
                        "5"
                    )
                ),
                1,
                10
            );

        } catch (NumberFormatException e) {
            rgbSpeed = 5;
        }
    }

    @Override
    public void onInitializeClient() {

        load();

        ClientTickEvents.END_CLIENT_TICK.register(
            this::tick
        );

        HudElementRegistry.addLast(
            Identifier.fromNamespaceAndPath(
                "novavisuals",
                "hud"
            ),
            (graphics, delta) -> renderHud(graphics)
        );

        AttackEntityCallback.EVENT.register(
            (player, world, hand, entity, hit) -> {

                Minecraft mc =
                    Minecraft.getInstance();

                if (
                    world != mc.level
                    || player != mc.player
                ) {
                    return InteractionResult.PASS;
                }

                if (
                    entity instanceof LivingEntity living
                ) {

                    target = living;

                    targetTime =
                        System.currentTimeMillis();

                    if (enabled[0]) {

                        burst(
                            living.getX(),
                            living.getY() + 1,
                            living.getZ(),
                            30
                        );
                    }
                }

                return InteractionResult.PASS;
            }
        );

        System.out.println(
            "[NOVA] Visuals initialized!"
        );
    }

    private void tick(Minecraft mc) {

        if (
            mc.player == null
            || mc.level == null
        ) {
            target = null;
            initialized = false;
            wasGround = false;
            wasDead = false;
            return;
        }

        boolean pressed = GLFW.glfwGetKey(
            mc.getWindow().handle(),
            GLFW.GLFW_KEY_RIGHT_SHIFT
        ) == GLFW.GLFW_PRESS;

        if (pressed && !shiftDown) {

            if (mc.screen == null) {
                mc.setScreen(new NovaScreen());

            } else if (
                mc.screen instanceof NovaScreen
            ) {
                save();
                mc.setScreen(null);
            }
        }

        shiftDown = pressed;

        var p = mc.player;

        if (!initialized) {
            wasGround = p.onGround();
            wasDead = p.isDeadOrDying();
            initialized = true;
        }

        // JUMP CIRCLES

        if (
            enabled[3]
            && wasGround
            && !p.onGround()
            && p.getDeltaMovement().y > 0.1
        ) {

            circle(
                p.getX(),
                p.getY() - 0.1,
                p.getZ(),
                0.95,
                64
            );
        }

        // TRAILS

        if (
            enabled[4]
            && p.getDeltaMovement()
                .horizontalDistanceSqr() > 0.002
        ) {

            for (int i = 0; i < 3; i++) {

                particle(
                    p.getX()
                        + random.nextGaussian() * 0.12,
                    p.getY() + 0.15,
                    p.getZ()
                        + random.nextGaussian() * 0.12,
                    i * 30,
                    0.85f
                );
            }
        }

        // LANDING EFFECT

        if (
            enabled[5]
            && !wasGround
            && p.onGround()
        ) {

            circle(
                p.getX(),
                p.getY() + 0.05,
                p.getZ(),
                1.15,
                48
            );
        }

        // DEATH EFFECT

        if (
            enabled[6]
            && p.isDeadOrDying()
            && !wasDead
        ) {

            burst(
                p.getX(),
                p.getY() + 0.8,
                p.getZ(),
                100
            );
        }

        // FIREFLIES

        if (
            enabled[8]
            && p.tickCount % 3 == 0
        ) {

            particle(
                p.getX()
                    + random.nextDouble() * 8 - 4,
                p.getY()
                    + random.nextDouble() * 3,
                p.getZ()
                    + random.nextDouble() * 8 - 4,
                random.nextInt(360),
                0.7f
            );
        }

        wasGround = p.onGround();
        wasDead = p.isDeadOrDying();
    }

    private static void circle(
        double x,
        double y,
        double z,
        double radius,
        int count
    ) {

        for (int i = 0; i < count; i++) {

            double angle =
                i * Math.PI * 2 / count;

            particle(
                x + Math.cos(angle) * radius,
                y,
                z + Math.sin(angle) * radius,
                i * 360 / count,
                0.95f
            );
        }
    }

    private static void particle(
        double x,
        double y,
        double z,
        int offset,
        float size
    ) {

        var level =
            Minecraft.getInstance().level;

        if (level == null) return;

        level.addParticle(
            new DustParticleOptions(
                rgb(offset) & 0xFFFFFF,
                size
            ),
            x, y, z,
            0, 0.01, 0
        );
    }

    private static void burst(
        double x,
        double y,
        double z,
        int count
    ) {

        for (int i = 0; i < count; i++) {

            particle(
                x + random.nextGaussian() * 0.5,
                y + random.nextGaussian() * 0.5,
                z + random.nextGaussian() * 0.5,
                random.nextInt(360),
                1.1f
            );
        }
    }

    private static void renderHud(
        GuiGraphics g
    ) {

        Minecraft mc =
            Minecraft.getInstance();

        if (
            mc.player == null
            || mc.options.hideGui
            || mc.screen instanceof NovaScreen
        ) return;

        var p = mc.player;

        int w = mc.getWindow()
            .getGuiScaledWidth();

        int h = mc.getWindow()
            .getGuiScaledHeight();

        // DAMAGE TINT

        if (
            enabled[2]
            && p.hurtTime > 0
        ) {

            int alpha =
                Math.min(90, p.hurtTime * 8);

            g.fill(
                0, 0,
                w, h,
                (alpha << 24) | 0xFF2050
            );
        }

        // WATERMARK

        if (enabled[9]) {

            String text =
                "NOVA  |  "
                + mc.getFps()
                + " FPS";

            int boxWidth =
                mc.font.width(text) + 16;

            g.fill(
                6, 6,
                6 + boxWidth, 26,
                0xD010101A
            );

            for (int i = 0; i < boxWidth; i++) {

                g.fill(
                    6 + i, 6,
                    7 + i, 8,
                    rgb(i * 2)
                );
            }

            g.drawString(
                mc.font,
                text,
                14, 12,
                rgb(0)
            );
        }

        // COORDINATES

        if (enabled[14]) {

            String xyz = String.format(
                "XYZ  %.1f  %.1f  %.1f",
                p.getX(),
                p.getY(),
                p.getZ()
            );

            g.drawString(
                mc.font,
                xyz,
                8,
                h - 18,
                rgb(70)
            );
        }

        // ARRAYLIST

        if (enabled[10]) {

            int y = 6;

            for (
                int i = 0;
                i < FEATURES.length;
                i++
            ) {

                if (!enabled[i]) continue;

                String text = FEATURES[i];

                int x =
                    w - mc.font.width(text) - 12;

                g.fill(
                    x - 5, y - 2,
                    w - 4, y + 10,
                    0xB010101A
                );

                g.fill(
                    w - 4, y - 2,
                    w - 2, y + 10,
                    rgb(i * 18)
                );

                g.drawString(
                    mc.font,
                    text,
                    x, y,
                    rgb(i * 18)
                );

                y += 13;

                if (y > h - 12) break;
            }
        }

        // KEYSTROKES

        if (enabled[11]) {

            key(
                g, "W", 27, 39,
                mc.options.keyUp.isDown()
            );

            key(
                g, "A", 7, 59,
                mc.options.keyLeft.isDown()
            );

            key(
                g, "S", 27, 59,
                mc.options.keyDown.isDown()
            );

            key(
                g, "D", 47, 59,
                mc.options.keyRight.isDown()
            );
        }

        // ARMOR HUD

        if (enabled[12]) {

            EquipmentSlot[] slots = {
                EquipmentSlot.HEAD,
                EquipmentSlot.CHEST,
                EquipmentSlot.LEGS,
                EquipmentSlot.FEET
            };

            int x = w / 2 - 40;

            for (EquipmentSlot slot : slots) {

                var item = p.getItemBySlot(slot);

                if (!item.isEmpty()) {

                    g.renderItem(
                        item,
                        x,
                        h - 65
                    );
                }

                x += 20;
            }
        }

        // POTION HUD

        if (enabled[13]) {

            int y = 88;

            for (
                var effect : p.getActiveEffects()
            ) {

                String name =
                    effect.getEffect().value().getDisplayName()
                        .getString();

                String duration =
                    effect.getDuration() < 0
                    ? "INF"
                    : effect.getDuration() / 20
                        + "s";

                g.drawString(
                    mc.font,
                    name + " " + duration,
                    8, y,
                    rgb(y)
                );

                y += 12;
            }
        }

        // RGB CROSSHAIR OVERLAY

        if (enabled[7]) {

            int x = w / 2;
            int y = h / 2;
            int color = rgb(0);

            g.fill(
                x - 7, y,
                x - 2, y + 1,
                color
            );

            g.fill(
                x + 2, y,
                x + 8, y + 1,
                color
            );

            g.fill(
                x, y - 7,
                x + 1, y - 2,
                color
            );

            g.fill(
                x, y + 2,
                x + 1, y + 8,
                color
            );
        }

        // TARGET HUD

        if (
            enabled[1]
            && target != null
            && !target.isRemoved()
            && target.level() == mc.level
            && System.currentTimeMillis()
                - targetTime < 4000
        ) {

            int x = w / 2 + 18;
            int y = h / 2 + 24;

            float hp = target.getHealth();

            float max = Math.max(
                1f,
                target.getMaxHealth()
            );

            int bar = (int) (
                112
                * Math.clamp(
                    hp / max,
                    0f, 1f
                )
            );

            g.fill(
                x, y,
                x + 124, y + 38,
                0xE010101A
            );

            g.fill(
                x, y,
                x + 124, y + 2,
                rgb(0)
            );

            g.drawString(
                mc.font,
                target.getName().getString(),
                x + 6, y + 5,
                rgb(0)
            );

            g.drawString(
                mc.font,
                String.format("%.1f HP", hp),
                x + 6, y + 16,
                0xFFFFFFFF
            );

            g.fill(
                x + 6, y + 29,
                x + 118, y + 33,
                0xFF30303A
            );

            g.fill(
                x + 6, y + 29,
                x + 6 + bar, y + 33,
                rgb(100)
            );
        }

        // RAINBOW SCREEN BORDER

        if (enabled[15]) {

            g.fill(
                0, 0,
                w, 2,
                rgb(0)
            );

            g.fill(
                0, h - 2,
                w, h,
                rgb(90)
            );

            g.fill(
                0, 0,
                2, h,
                rgb(180)
            );

            g.fill(
                w - 2, 0,
                w, h,
                rgb(270)
            );
        }
    }

    private static void key(
        GuiGraphics g,
        String text,
        int x,
        int y,
        boolean pressed
    ) {

        var font =
            Minecraft.getInstance().font;

        g.fill(
            x, y,
            x + 18, y + 18,
            pressed
                ? rgb(0)
                : 0xC0151520
        );

        g.drawCenteredString(
            font,
            text,
            x + 9,
            y + 5,
            0xFFFFFFFF
        );
    }
}
""")

# ==========================================
# NOVA CLICK GUI
# ==========================================

write("src/main/java/dev/nova/NovaScreen.java", r"""
package dev.nova;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;

public class NovaScreen extends Screen {

    private int category = 0;

    private static final String[] CATEGORIES = {
        "Combat",
        "Movement",
        "Player",
        "Render",
        "World",
        "HUD",
        "Cosmetics",
        "Settings"
    };

    private static final int[][] MODULES = {
        {0, 1, 2},
        {3, 4, 5},
        {6},
        {7, 15},
        {8},
        {9, 10, 11, 12, 13, 14},
        {},
        {}
    };

    public NovaScreen() {

        super(
            Component.literal("NOVA Visuals")
        );
    }

    private int left() {
        return width / 2 - 154;
    }

    private int top() {
        return height / 2 - 111;
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void render(
        GuiGraphics g,
        int mouseX,
        int mouseY,
        float delta
    ) {

        int x = left();
        int y = top();

        // BACKGROUND

        g.fill(
            0, 0,
            width, height,
            0x88000000
        );

        // SHADOW

        g.fill(
            x - 3, y - 3,
            x + 311, y + 225,
            0x55000000
        );

        // MAIN PANEL

        g.fill(
            x, y,
            x + 308, y + 222,
            0xFA101018
        );

        // SIDEBAR

        g.fill(
            x, y + 30,
            x + 92, y + 222,
            0xFF15151F
        );

        // HEADER

        g.fill(
            x, y + 2,
            x + 308, y + 29,
            0xFF191925
        );

        // RAINBOW STRIP

        for (int i = 0; i < 308; i++) {

            g.fill(
                x + i, y,
                x + i + 1, y + 2,
                NovaClient.rgb(i)
            );
        }

        // LOGO

        g.drawString(
            font,
            "N O V A",
            x + 12,
            y + 11,
            NovaClient.rgb(0)
        );

        g.drawString(
            font,
            "VISUALS",
            x + 73,
            y + 11,
            0xFFF0F0FF
        );

        g.drawString(
            font,
            "ALPHA",
            x + 261,
            y + 11,
            NovaClient.rgb(100)
        );

        // CATEGORY LIST

        for (
            int i = 0;
            i < CATEGORIES.length;
            i++
        ) {

            int cy = y + 35 + i * 21;

            boolean hover =
                mouseX >= x + 5
                && mouseX <= x + 87
                && mouseY >= cy
                && mouseY <= cy + 18;

            int background =
                category == i
                    ? 0xFF303044
                    : hover
                        ? 0xFF252536
                        : 0xFF15151F;

            g.fill(
                x + 5, cy,
                x + 87, cy + 18,
                background
            );

            if (category == i) {

                g.fill(
                    x + 5, cy,
                    x + 8, cy + 18,
                    NovaClient.rgb(i * 30)
                );
            }

            g.drawString(
                font,
                CATEGORIES[i],
                x + 14,
                cy + 5,
                category == i
                    ? NovaClient.rgb(i * 30)
                    : 0xFFBBBBCC
            );
        }

        // FOOTER

        g.drawString(
            font,
            "RSHIFT",
            x + 13,
            y + 207,
            NovaClient.rgb(140)
        );

        // CATEGORY TITLE

        g.drawString(
            font,
            CATEGORIES[category],
            x + 102,
            y + 38,
            NovaClient.rgb(0)
        );

        g.fill(
            x + 102,
            y + 50,
            x + 299,
            y + 51,
            0xFF303040
        );

        // SETTINGS

        if (category == 7) {

            g.drawString(
                font,
                "RGB Speed",
                x + 104,
                y + 65,
                0xFFFFFFFF
            );

            for (int i = 0; i < 10; i++) {

                int bx = x + 104 + i * 18;

                g.fill(
                    bx,
                    y + 82,
                    bx + 15,
                    y + 96,
                    i < NovaClient.rgbSpeed
                        ? NovaClient.rgb(i * 30)
                        : 0xFF303040
                );
            }

            g.drawString(
                font,
                "Speed: " + NovaClient.rgbSpeed,
                x + 104,
                y + 107,
                NovaClient.rgb(0)
            );

            g.drawString(
                font,
                "Auto Save: ON",
                x + 104,
                y + 130,
                0xFF55FF88
            );

            g.drawString(
                font,
                "Menu: Right Shift",
                x + 104,
                y + 150,
                0xFFBBBBCC
            );

            g.drawString(
                font,
                "NOVA Visuals 0.1.0",
                x + 104,
                y + 180,
                NovaClient.rgb(180)
            );

            return;
        }

        // COSMETICS PLACEHOLDER

        if (category == 6) {

            g.drawString(
                font,
                "Coming soon",
                x + 105,
                y + 70,
                NovaClient.rgb(0)
            );

            g.drawString(
                font,
                "Wings / Cape / Halo",
                x + 105,
                y + 90,
                0xFF9999AA
            );

            return;
        }

        // MODULE LIST

        int[] modules = MODULES[category];

        for (
            int row = 0;
            row < modules.length;
            row++
        ) {

            int i = modules[row];

            int ry = y + 57 + row * 24;

            boolean hover =
                mouseX >= x + 100
                && mouseX <= x + 299
                && mouseY >= ry
                && mouseY <= ry + 20;

            g.fill(
                x + 100, ry,
                x + 299, ry + 20,
                hover
                    ? 0xFF303045
                    : 0xFF1D1D2B
            );

            boolean state =
                NovaClient.enabled[i];

            g.drawString(
                font,
                NovaClient.FEATURES[i],
                x + 107,
                ry + 6,
                state
                    ? 0xFFFFFFFF
                    : 0xFF9999AA
            );

            int color = state
                ? NovaClient.rgb(i * 25)
                : 0xFF444453;

            // TOGGLE

            g.fill(
                x + 267,
                ry + 5,
                x + 292,
                ry + 15,
                color
            );

            int knob = state
                ? x + 283
                : x + 269;

            g.fill(
                knob,
                ry + 6,
                knob + 7,
                ry + 14,
                0xFFFFFFFF
            );
        }

        g.drawString(
            font,
            "NOVA / 1.21.11",
            x + 211,
            y + 207,
            0xFF777788
        );
    }

    @Override
    public boolean mouseClicked(
        MouseButtonEvent event,
        boolean doubleClick
    ) {

        if (event.button() != 0) {
            return false;
        }

        double mx = event.x();
        double my = event.y();

        int x = left();
        int y = top();

        // SELECT CATEGORY

        for (
            int i = 0;
            i < CATEGORIES.length;
            i++
        ) {

            int cy = y + 35 + i * 21;

            if (
                mx >= x + 5
                && mx <= x + 87
                && my >= cy
                && my <= cy + 18
            ) {

                category = i;
                return true;
            }
        }

        // RGB SETTINGS

        if (category == 7) {

            for (int i = 0; i < 10; i++) {

                int bx = x + 104 + i * 18;

                if (
                    mx >= bx
                    && mx <= bx + 15
                    && my >= y + 82
                    && my <= y + 96
                ) {

                    NovaClient.rgbSpeed = i + 1;

                    NovaClient.save();

                    return true;
                }
            }

            return false;
        }

        // ENABLE OR DISABLE MODULE

        int[] modules = MODULES[category];

        for (
            int row = 0;
            row < modules.length;
            row++
        ) {

            int i = modules[row];

            int ry = y + 57 + row * 24;

            if (
                mx >= x + 100
                && mx <= x + 299
                && my >= ry
                && my <= ry + 20
            ) {

                NovaClient.enabled[i] =
                    !NovaClient.enabled[i];

                NovaClient.save();

                return true;
            }
        }

        return false;
    }

    @Override
    public void onClose() {

        NovaClient.save();

        super.onClose();
    }
}
""")

# ==========================================
# FINISH PROJECT GENERATION
# ==========================================

print("")
print("===================================")
print("       NOVA VISUALS 0.1.0")
print("===================================")
print("Minecraft: 1.21.11")
print("Loader: Fabric")
print("Java: 21")

# ==========================================
# NOVA VISUALS 0.2.0
# CUSTOMIZATION UPDATE
# ADD THIS AFTER THE ORIGINAL GENERATOR
# ==========================================

import re

print("[NOVA] Installing customization update...")

java_dir = root / "src/main/java/dev/nova"

# ==========================================
# COLOR AND SETTINGS SYSTEM
# ==========================================

write("src/main/java/dev/nova/NovaStyle.java", r"""
package dev.nova;

import java.awt.Color;
import java.util.Properties;

public class NovaStyle {

    public static final String[] GROUPS = {
        "Client",
        "Visuals",
        "HUD",
        "Particles"
    };

    public static final int[] GROUP = {
        3, 2, 3, 1,
        1, 1, 3, 2,
        3, 2, 2, 2,
        2, 2, 2, 2
    };

    public static final int[] PRESETS = {
        0xFFFFFF,
        0xAAAAAA,
        0xFF4040,
        0xFF8800,
        0xFFD700,
        0x45FF80,
        0x35DDFF,
        0x4488FF,
        0xA855FF,
        0xFF65B5
    };

    public static final String[] PARAMS = {
        "Amount",
        "Duration (sec)",
        "Intensity",
        "Radius x10",
        "Amount",
        "Radius x10",
        "Amount",
        "Size",
        "Tick delay",
        "Position X",
        "Line spacing",
        "Position Y",
        "Bottom offset",
        "Position Y",
        "Bottom offset",
        "Thickness"
    };

    public static final int[] MIN = {
        1, 1, 1, 3,
        1, 3, 5, 3,
        1, 2, 10, 5,
        20, 5, 10, 1
    };

    public static final int[] MAX = {
        100, 15, 20, 30,
        12, 30, 200, 20,
        20, 150, 25, 180,
        150, 180, 150, 8
    };

    public static final int[] DEFAULTS = {
        30, 4, 8, 10,
        3, 12, 100, 7,
        3, 6, 13, 39,
        65, 88, 18, 2
    };

    public static int[] values =
        DEFAULTS.clone();

    public static int[] colors =
        new int[20];

    public static boolean[] rainbow =
        new boolean[20];

    public static boolean[] custom =
        new boolean[16];

    static {
        reset();
    }

    public static void reset() {

        values = DEFAULTS.clone();

        for (int i = 0; i < colors.length; i++) {
            colors[i] = 0xFFFFFF;
            rainbow[i] = false;
        }

        for (int i = 0; i < custom.length; i++) {
            custom[i] = false;
        }
    }

    public static int get(int id) {
        return values[id];
    }

    public static int source(int feature) {

        if (custom[feature]) {
            return feature + 4;
        }

        return GROUP[feature];
    }

    public static int color(
        int index,
        int offset
    ) {

        if (rainbow[index]) {

            float hue = (
                System.currentTimeMillis()
                % 60000L
            ) * NovaClient.rgbSpeed
                / 15000f;

            hue += offset / 360f;

            return Color.HSBtoRGB(
                hue % 1f,
                0.8f,
                1f
            );
        }

        return 0xFF000000 | colors[index];
    }

    public static int feature(
        int id,
        int offset
    ) {

        return color(
            source(id),
            offset
        );
    }

    public static int ui(int offset) {
        return color(0, offset);
    }

    private static int readInt(
        Properties p,
        String key,
        int fallback
    ) {

        try {

            return Integer.parseInt(
                p.getProperty(
                    key,
                    Integer.toString(fallback)
                )
            );

        } catch (Exception e) {
            return fallback;
        }
    }

    public static void load(Properties p) {

        for (int i = 0; i < 20; i++) {

            colors[i] = readInt(
                p,
                "color." + i,
                0xFFFFFF
            ) & 0xFFFFFF;

            rainbow[i] =
                Boolean.parseBoolean(
                    p.getProperty(
                        "rainbow." + i,
                        "false"
                    )
                );
        }

        for (int i = 0; i < 16; i++) {

            custom[i] =
                Boolean.parseBoolean(
                    p.getProperty(
                        "custom." + i,
                        "false"
                    )
                );

            values[i] = Math.clamp(
                readInt(
                    p,
                    "value." + i,
                    DEFAULTS[i]
                ),
                MIN[i],
                MAX[i]
            );
        }
    }

    public static void save(Properties p) {

        for (int i = 0; i < 20; i++) {

            p.setProperty(
                "color." + i,
                Integer.toString(colors[i])
            );

            p.setProperty(
                "rainbow." + i,
                Boolean.toString(rainbow[i])
            );
        }

        for (int i = 0; i < 16; i++) {

            p.setProperty(
                "custom." + i,
                Boolean.toString(custom[i])
            );

            p.setProperty(
                "value." + i,
                Integer.toString(values[i])
            );
        }
    }
}
""")

# ==========================================
# UPDATE EXISTING CLIENT
# ==========================================

client_file = java_dir / "NovaClient.java"

client = client_file.read_text(
    encoding="utf-8"
)


def replace_once(old, new):
    global client

    if old not in client:
        raise RuntimeError(
            "NOVA update: cannot find: "
            + old[:100]
        )

    client = client.replace(old, new, 1)


# Save settings

replace_once(
    "props.store(",
    "NovaStyle.save(props);\n"
    "                props.store("
)

# Load settings

replace_once(
    "props.load(stream);",
    "props.load(stream);\n"
    "                NovaStyle.load(props);"
)

# Correct potion effect name if needed

client = client.replace(
    "effect.getDisplayName()",
    "effect.getEffect().value().getDisplayName()"
)

# Feature-specific parameters

replace_once(
    "living.getZ(),\n                            30",
    "living.getZ(),\n"
    "                            NovaStyle.get(0), 0"
)

replace_once(
    "0.95,\n                64",
    "NovaStyle.get(3) / 10.0,\n"
    "                64, 3"
)

replace_once(
    "1.15,\n                48",
    "NovaStyle.get(5) / 10.0,\n"
    "                48, 5"
)

replace_once(
    "p.getZ(),\n                100",
    "p.getZ(),\n"
    "                NovaStyle.get(6), 6"
)

replace_once(
    "i < 3; i++",
    "i < NovaStyle.get(4); i++"
)

replace_once(
    "p.tickCount % 3 == 0",
    "p.tickCount % NovaStyle.get(8) == 0"
)

# Add color IDs to particle functions

replace_once(
    "double radius,\n        int count",
    "double radius,\n"
    "        int count,\n"
    "        int feature"
)

replace_once(
    "double z,\n        int count",
    "double z,\n"
    "        int count,\n"
    "        int feature"
)

replace_once(
    "int offset,\n        float size",
    "int offset,\n"
    "        float size,\n"
    "        int feature"
)

replace_once(
    "rgb(offset) & 0xFFFFFF",
    "NovaStyle.feature(feature, offset) & 0xFFFFFF"
)

replace_once(
    "0.85f\n",
    "0.85f, 4\n"
)

replace_once(
    "0.7f\n",
    "0.7f, 8\n"
)

replace_once(
    "0.95f\n",
    "0.95f, feature\n"
)

replace_once(
    "1.1f\n",
    "1.1f, feature\n"
)

# ==========================================
# NEW CUSTOMIZABLE HUD
# ==========================================

hud_start = client.index(
    "private static void renderHud("
)

client = client[:hud_start] + r"""
private static void renderHud(GuiGraphics g) {

        Minecraft mc = Minecraft.getInstance();

        if (
            mc.player == null
            || mc.options.hideGui
            || mc.screen instanceof NovaScreen
        ) return;

        var p = mc.player;

        int w = mc.getWindow()
            .getGuiScaledWidth();

        int h = mc.getWindow()
            .getGuiScaledHeight();

        // DAMAGE TINT

        if (enabled[2] && p.hurtTime > 0) {

            int alpha = Math.min(
                180,
                p.hurtTime * NovaStyle.get(2)
            );

            int color =
                NovaStyle.feature(2, 0);

            g.fill(
                0, 0, w, h,
                (alpha << 24)
                | (color & 0xFFFFFF)
            );
        }

        // WATERMARK

        if (enabled[9]) {

            String text =
                "NOVA  |  " + mc.getFps() + " FPS";

            int x = NovaStyle.get(9);

            int width =
                mc.font.width(text) + 16;

            g.fill(
                x, 6,
                x + width, 26,
                0xD0101014
            );

            for (int i = 0; i < width; i++) {

                g.fill(
                    x + i, 6,
                    x + i + 1, 8,
                    NovaStyle.feature(9, i * 2)
                );
            }

            g.drawString(
                mc.font,
                text,
                x + 8, 12,
                NovaStyle.feature(9, 0)
            );
        }

        // COORDINATES

        if (enabled[14]) {

            String xyz = String.format(
                "XYZ  %.1f  %.1f  %.1f",
                p.getX(),
                p.getY(),
                p.getZ()
            );

            g.drawString(
                mc.font,
                xyz,
                8,
                h - NovaStyle.get(14),
                NovaStyle.feature(14, 0)
            );
        }

        // ARRAYLIST

        if (enabled[10]) {

            int y = 6;

            for (
                int i = 0;
                i < FEATURES.length;
                i++
            ) {

                if (!enabled[i]) continue;

                String text = FEATURES[i];

                int x =
                    w - mc.font.width(text) - 12;

                int color =
                    NovaStyle.feature(10, i * 20);

                g.fill(
                    x - 5, y - 2,
                    w - 4, y + 10,
                    0xB0101014
                );

                g.fill(
                    w - 4, y - 2,
                    w - 2, y + 10,
                    color
                );

                g.drawString(
                    mc.font,
                    text,
                    x, y,
                    color
                );

                y += NovaStyle.get(10);

                if (y > h - 12) break;
            }
        }

        // KEYSTROKES

        if (enabled[11]) {

            int y = NovaStyle.get(11);

            key(
                g, "W", 27, y,
                mc.options.keyUp.isDown()
            );

            key(
                g, "A", 7, y + 20,
                mc.options.keyLeft.isDown()
            );

            key(
                g, "S", 27, y + 20,
                mc.options.keyDown.isDown()
            );

            key(
                g, "D", 47, y + 20,
                mc.options.keyRight.isDown()
            );
        }

        // ARMOR HUD

        if (enabled[12]) {

            EquipmentSlot[] slots = {
                EquipmentSlot.HEAD,
                EquipmentSlot.CHEST,
                EquipmentSlot.LEGS,
                EquipmentSlot.FEET
            };

            int x = w / 2 - 40;

            int y = h - NovaStyle.get(12);

            for (EquipmentSlot slot : slots) {

                var item =
                    p.getItemBySlot(slot);

                if (!item.isEmpty()) {

                    int c =
                        NovaStyle.feature(12, x);

                    g.fill(
                        x - 1, y - 1,
                        x + 17, y + 17,
                        0x40000000
                        | (c & 0xFFFFFF)
                    );

                    g.fill(
                        x - 1, y + 17,
                        x + 17, y + 18,
                        c
                    );

                    g.renderItem(item, x, y);
                }

                x += 20;
            }
        }

        // POTION HUD

        if (enabled[13]) {

            int y = NovaStyle.get(13);

            for (
                var effect : p.getActiveEffects()
            ) {

                String name =
                    effect.getEffect()
                        .value()
                        .getDisplayName()
                        .getString();

                String duration =
                    effect.getDuration() < 0
                    ? "INF"
                    : effect.getDuration() / 20
                        + "s";

                g.drawString(
                    mc.font,
                    name + " " + duration,
                    8, y,
                    NovaStyle.feature(13, y)
                );

                y += 12;
            }
        }

        // CROSSHAIR

        if (enabled[7]) {

            int x = w / 2;
            int y = h / 2;

            int s = NovaStyle.get(7);

            int c = NovaStyle.feature(7, 0);

            g.fill(x-s, y, x-2, y+1, c);
            g.fill(x+2, y, x+s+1, y+1, c);

            g.fill(x, y-s, x+1, y-2, c);
            g.fill(x, y+2, x+1, y+s+1, c);
        }

        // TARGET HUD

        if (
            enabled[1]
            && target != null
            && !target.isRemoved()
            && target.level() == mc.level
            && System.currentTimeMillis()
                - targetTime
                < NovaStyle.get(1) * 1000L
        ) {

            int x = w / 2 + 18;
            int y = h / 2 + 24;

            float hp = target.getHealth();

            float max = Math.max(
                1f,
                target.getMaxHealth()
            );

            int bar = (int) (
                112 * Math.clamp(
                    hp / max, 0f, 1f
                )
            );

            int color =
                NovaStyle.feature(1, 0);

            g.fill(
                x, y,
                x + 124, y + 38,
                0xE0101014
            );

            g.fill(
                x, y,
                x + 124, y + 2,
                color
            );

            g.drawString(
                mc.font,
                target.getName().getString(),
                x + 6, y + 5,
                color
            );

            g.drawString(
                mc.font,
                String.format("%.1f HP", hp),
                x + 6, y + 16,
                0xFFFFFFFF
            );

            g.fill(
                x + 6, y + 29,
                x + 118, y + 33,
                0xFF303035
            );

            g.fill(
                x + 6, y + 29,
                x + 6 + bar, y + 33,
                NovaStyle.feature(1, 80)
            );
        }

        // SCREEN BORDER

        if (enabled[15]) {

            int t = NovaStyle.get(15);

            g.fill(
                0, 0, w, t,
                NovaStyle.feature(15, 0)
            );

            g.fill(
                0, h-t, w, h,
                NovaStyle.feature(15, 90)
            );

            g.fill(
                0, 0, t, h,
                NovaStyle.feature(15, 180)
            );

            g.fill(
                w-t, 0, w, h,
                NovaStyle.feature(15, 270)
            );
        }
    }

    private static void key(
        GuiGraphics g,
        String text,
        int x,
        int y,
        boolean pressed
    ) {

        var font =
            Minecraft.getInstance().font;

        int color =
            NovaStyle.feature(11, x);

        g.fill(
            x, y,
            x + 18, y + 18,
            pressed
                ? color
                : 0xC018181C
        );

        g.drawCenteredString(
            font,
            text,
            x + 9,
            y + 5,
            pressed
                ? 0xFF101014
                : color
        );
    }
}
"""

client_file.write_text(
    client,
    encoding="utf-8"
)

# ==========================================
# NOVA NEW CLICKGUI
# ==========================================

write("src/main/java/dev/nova/NovaScreen.java", r"""
package dev.nova;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;

public class NovaScreen extends Screen {

    private static final String[] CATEGORIES = {
        "Combat",
        "Movement",
        "Player",
        "Render",
        "World",
        "HUD",
        "Cosmetics",
        "Themes",
        "Settings"
    };

    private static final int[][] MODULES = {
        {0, 1, 2},
        {3, 4, 5},
        {6},
        {7, 15},
        {8},
        {9, 10, 11, 12, 13, 14},
        {},
        {},
        {}
    };

    private int category = 0;

    private int selected = -1;

    private int editor = -1;

    private static final int WHITE = 0xFFFFFFFF;
    private static final int MUTED = 0xFFAAAAAF;
    private static final int PANEL = 0xFF1C1C21;

    public NovaScreen() {
        super(Component.literal("NOVA Visuals"));
    }

    private int left() {
        return width / 2 - 156;
    }

    private int top() {
        return height / 2 - 112;
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    private boolean inside(
        double mx,
        double my,
        int x,
        int y,
        int w,
        int h
    ) {

        return mx >= x
            && mx < x + w
            && my >= y
            && my < y + h;
    }

    private void box(
        GuiGraphics g,
        int x,
        int y,
        int w,
        int h,
        int color
    ) {

        g.fill(
            x + 2, y,
            x + w - 2, y + h,
            color
        );

        g.fill(
            x + 1, y + 1,
            x + 2, y + h - 1,
            color
        );

        g.fill(
            x + w - 2, y + 1,
            x + w - 1, y + h - 1,
            color
        );

        g.fill(
            x, y + 2,
            x + 1, y + h - 2,
            color
        );

        g.fill(
            x + w - 1, y + 2,
            x + w, y + h - 2,
            color
        );
    }

    private void text(
        GuiGraphics g,
        String value,
        int x,
        int y,
        int color
    ) {

        g.drawString(
            font,
            value,
            x, y,
            color
        );
    }

    private void toggle(
        GuiGraphics g,
        int x,
        int y,
        boolean state
    ) {

        box(
            g, x, y,
            23, 11,
            state
                ? NovaStyle.ui(0)
                : 0xFF414147
        );

        box(
            g,
            x + (state ? 13 : 2),
            y + 2,
            8, 7,
            state
                ? 0xFF141418
                : 0xFFBBBBBB
        );
    }

    @Override
    public void render(
        GuiGraphics g,
        int mx,
        int my,
        float delta
    ) {

        int x = left();
        int y = top();

        int accent = NovaStyle.ui(0);

        g.fill(
            0, 0,
            width, height,
            0x78000000
        );

        box(
            g,
            x - 3, y - 3,
            318, 230,
            0x60000000
        );

        box(
            g, x, y,
            312, 224,
            0xFA101014
        );

        box(
            g,
            x + 4, y + 30,
            88, 190,
            0xFF16161A
        );

        for (int i = 3; i < 309; i++) {

            g.fill(
                x + i, y,
                x + i + 1, y + 2,
                NovaStyle.ui(i)
            );
        }

        text(
            g, "N O V A",
            x + 13, y + 11,
            accent
        );

        text(
            g, "VISUALS",
            x + 74, y + 11,
            WHITE
        );

        text(
            g, "0.2.0",
            x + 266, y + 11,
            accent
        );

        for (
            int i = 0;
            i < CATEGORIES.length;
            i++
        ) {

            int cy = y + 34 + i * 20;

            boolean hover = inside(
                mx, my,
                x + 7, cy,
                82, 18
            );

            if (category == i || hover) {

                box(
                    g,
                    x + 7, cy,
                    82, 18,
                    category == i
                        ? 0xFF303035
                        : 0xFF232329
                );
            }

            if (category == i) {

                g.fill(
                    x + 7, cy + 3,
                    x + 9, cy + 15,
                    accent
                );
            }

            text(
                g,
                CATEGORIES[i],
                x + 14,
                cy + 5,
                category == i
                    ? accent
                    : MUTED
            );
        }

        if (editor >= 0) {

            renderEditor(g, x, y);
            return;
        }

        if (selected >= 0) {

            renderFeature(g, x, y);
            return;
        }

        text(
            g,
            CATEGORIES[category],
            x + 102,
            y + 37,
            accent
        );

        g.fill(
            x + 102, y + 49,
            x + 303, y + 50,
            0xFF323237
        );

        if (category == 7) {

            renderThemes(g, x, y);
            return;
        }

        if (category == 8) {

            renderSettings(g, x, y);
            return;
        }

        if (category == 6) {

            text(
                g,
                "Coming soon",
                x + 105, y + 70,
                MUTED
            );

            return;
        }

        int[] modules = MODULES[category];

        for (
            int row = 0;
            row < modules.length;
            row++
        ) {

            int id = modules[row];

            int ry = y + 56 + row * 23;

            boolean hover = inside(
                mx, my,
                x + 100, ry,
                203, 20
            );

            box(
                g,
                x + 100, ry,
                203, 20,
                hover
                    ? 0xFF2C2C33
                    : PANEL
            );

            text(
                g,
                NovaClient.FEATURES[id],
                x + 106,
                ry + 6,
                NovaClient.enabled[id]
                    ? WHITE
                    : MUTED
            );

            box(
                g,
                x + 261,
                ry + 6,
                8, 8,
                NovaStyle.feature(id, 0)
            );

            toggle(
                g,
                x + 275,
                ry + 5,
                NovaClient.enabled[id]
            );
        }

        text(
            g,
            "RMB: Settings",
            x + 103,
            y + 207,
            MUTED
        );
    }

    private void renderFeature(
        GuiGraphics g,
        int x,
        int y
    ) {

        int id = selected;

        text(
            g,
            "< Back",
            x + 102, y + 37,
            NovaStyle.ui(0)
        );

        text(
            g,
            NovaClient.FEATURES[id],
            x + 155, y + 37,
            WHITE
        );

        box(
            g,
            x + 101, y + 57,
            201, 20,
            PANEL
        );

        text(
            g,
            "Enabled",
            x + 107, y + 63,
            WHITE
        );

        toggle(
            g,
            x + 274, y + 62,
            NovaClient.enabled[id]
        );

        box(
            g,
            x + 101, y + 82,
            201, 20,
            PANEL
        );

        text(
            g,
            "Custom Color",
            x + 107, y + 88,
            WHITE
        );

        toggle(
            g,
            x + 274, y + 87,
            NovaStyle.custom[id]
        );

        box(
            g,
            x + 101, y + 107,
            201, 20,
            PANEL
        );

        text(
            g,
            "Choose Color",
            x + 107, y + 113,
            WHITE
        );

        box(
            g,
            x + 274, y + 111,
            23, 12,
            NovaStyle.feature(id, 0)
        );

        text(
            g,
            NovaStyle.PARAMS[id]
                + ": " + NovaStyle.values[id],
            x + 105,
            y + 139,
            WHITE
        );

        int min = NovaStyle.MIN[id];
        int max = NovaStyle.MAX[id];

        float progress = (
            NovaStyle.values[id] - min
        ) / (float) (max - min);

        box(
            g,
            x + 105, y + 155,
            190, 8,
            0xFF35353B
        );

        int amount = (int) (190 * progress);

        if (amount >= 5) {

            box(
                g,
                x + 105, y + 155,
                amount, 8,
                NovaStyle.ui(0)
            );
        }

        box(
            g,
            x + 101, y + 183,
            201, 20,
            PANEL
        );

        text(
            g,
            "Reset Feature",
            x + 107,
            y + 189,
            WHITE
        );
    }

    private void renderThemes(
        GuiGraphics g,
        int x,
        int y
    ) {

        for (int i = 0; i < 4; i++) {

            int ry = y + 57 + i * 26;

            box(
                g,
                x + 101, ry,
                201, 22,
                PANEL
            );

            text(
                g,
                NovaStyle.GROUPS[i] + " Color",
                x + 107,
                ry + 7,
                WHITE
            );

            box(
                g,
                x + 271,
                ry + 5,
                25, 12,
                NovaStyle.color(i, 0)
            );
        }

        box(
            g,
            x + 101, y + 169,
            201, 20,
            PANEL
        );

        text(
            g,
            "Reset Colors & Values",
            x + 107, y + 175,
            WHITE
        );

        text(
            g,
            "Click a row to edit",
            x + 105, y + 204,
            MUTED
        );
    }

    private void renderSettings(
        GuiGraphics g,
        int x,
        int y
    ) {

        text(
            g,
            "Rainbow Speed: "
                + NovaClient.rgbSpeed,
            x + 104, y + 65,
            WHITE
        );

        for (int i = 0; i < 10; i++) {

            box(
                g,
                x + 105 + i * 19,
                y + 83,
                16, 12,
                i < NovaClient.rgbSpeed
                    ? NovaStyle.ui(i * 30)
                    : 0xFF35353B
            );
        }

        text(
            g,
            "Auto Save: ON",
            x + 105, y + 115,
            NovaStyle.ui(0)
        );

        text(
            g,
            "Menu: Right Shift",
            x + 105, y + 136,
            WHITE
        );

        text(
            g,
            "LMB: Toggle",
            x + 105, y + 157,
            MUTED
        );

        text(
            g,
            "RMB: Configure",
            x + 105, y + 175,
            MUTED
        );

        text(
            g,
            "NOVA Visuals 0.2.0",
            x + 105, y + 204,
            NovaStyle.ui(0)
        );
    }

    private void renderEditor(
        GuiGraphics g,
        int x,
        int y
    ) {

        int id = editor;

        text(
            g,
            "< Back",
            x + 102, y + 37,
            NovaStyle.ui(0)
        );

        text(
            g,
            "Color Picker",
            x + 157, y + 37,
            WHITE
        );

        int color = NovaStyle.colors[id];

        box(
            g,
            x + 102, y + 54,
            198, 19,
            PANEL
        );

        text(
            g,
            String.format(
                "#%06X",
                color & 0xFFFFFF
            ),
            x + 108, y + 60,
            WHITE
        );

        box(
            g,
            x + 259, y + 58,
            35, 11,
            NovaStyle.color(id, 0)
        );

        for (int i = 0; i < 10; i++) {

            box(
                g,
                x + 104 + i * 19,
                y + 80,
                15, 14,
                0xFF000000
                | NovaStyle.PRESETS[i]
            );
        }

        int[] channels = {
            (color >> 16) & 255,
            (color >> 8) & 255,
            color & 255
        };

        int[] channelColors = {
            0xFFFF5555,
            0xFF55FF77,
            0xFF5588FF
        };

        String[] names = {
            "R", "G", "B"
        };

        for (int i = 0; i < 3; i++) {

            int ry = y + 104 + i * 23;

            text(
                g,
                names[i] + " " + channels[i],
                x + 105,
                ry,
                channelColors[i]
            );

            box(
                g,
                x + 149,
                ry,
                147, 8,
                0xFF35353B
            );

            int amount =
                channels[i] * 147 / 255;

            if (amount >= 5) {

                box(
                    g,
                    x + 149,
                    ry,
                    amount, 8,
                    channelColors[i]
                );
            }
        }

        box(
            g,
            x + 102, y + 172,
            198, 20,
            PANEL
        );

        text(
            g,
            "Rainbow",
            x + 108, y + 178,
            WHITE
        );

        toggle(
            g,
            x + 271, y + 177,
            NovaStyle.rainbow[id]
        );

        text(
            g,
            "Auto Save",
            x + 105, y + 204,
            MUTED
        );
    }

    @Override
    public boolean mouseClicked(
        MouseButtonEvent event,
        boolean doubleClick
    ) {

        int button = event.button();

        if (button != 0 && button != 1) {
            return false;
        }

        double mx = event.x();
        double my = event.y();

        int x = left();
        int y = top();

        if (button == 0) {

            for (
                int i = 0;
                i < CATEGORIES.length;
                i++
            ) {

                int cy = y + 34 + i * 20;

                if (inside(
                    mx, my,
                    x + 7, cy,
                    82, 18
                )) {

                    category = i;
                    selected = -1;
                    editor = -1;

                    return true;
                }
            }
        }

        if (editor >= 0) {

            if (button != 0) return false;

            return clickEditor(mx, my, x, y);
        }

        if (selected >= 0) {

            if (button != 0) return false;

            return clickFeature(mx, my, x, y);
        }

        if (category == 7) {

            if (button != 0) return false;

            for (int i = 0; i < 4; i++) {

                int ry = y + 57 + i * 26;

                if (inside(
                    mx, my,
                    x + 101, ry,
                    201, 22
                )) {

                    editor = i;
                    return true;
                }
            }

            if (inside(
                mx, my,
                x + 101, y + 169,
                201, 20
            )) {

                NovaStyle.reset();
                NovaClient.save();

                return true;
            }

            return false;
        }

        if (category == 8) {

            if (button != 0) return false;

            for (int i = 0; i < 10; i++) {

                if (inside(
                    mx, my,
                    x + 105 + i * 19,
                    y + 83,
                    16, 12
                )) {

                    NovaClient.rgbSpeed = i + 1;
                    NovaClient.save();

                    return true;
                }
            }

            return false;
        }

        int[] modules = MODULES[category];

        for (
            int row = 0;
            row < modules.length;
            row++
        ) {

            int id = modules[row];

            int ry = y + 56 + row * 23;

            if (inside(
                mx, my,
                x + 100, ry,
                203, 20
            )) {

                if (button == 1) {

                    selected = id;

                } else {

                    NovaClient.enabled[id] =
                        !NovaClient.enabled[id];

                    NovaClient.save();
                }

                return true;
            }
        }

        return false;
    }

    private boolean clickFeature(
        double mx,
        double my,
        int x,
        int y
    ) {

        int id = selected;

        if (inside(
            mx, my,
            x + 100, y + 31,
            53, 19
        )) {

            selected = -1;
            return true;
        }

        if (inside(
            mx, my,
            x + 101, y + 57,
            201, 20
        )) {

            NovaClient.enabled[id] =
                !NovaClient.enabled[id];

        } else if (inside(
            mx, my,
            x + 101, y + 82,
            201, 20
        )) {

            NovaStyle.custom[id] =
                !NovaStyle.custom[id];

        } else if (inside(
            mx, my,
            x + 101, y + 107,
            201, 20
        )) {

            NovaStyle.custom[id] = true;

            editor = id + 4;

        } else if (inside(
            mx, my,
            x + 105, y + 150,
            191, 18
        )) {

            double percent = Math.clamp(
                (mx - x - 105) / 190.0,
                0.0,
                1.0
            );

            int min = NovaStyle.MIN[id];
            int max = NovaStyle.MAX[id];

            NovaStyle.values[id] =
                min + (int) Math.round(
                    percent * (max - min)
                );

        } else if (inside(
            mx, my,
            x + 101, y + 183,
            201, 20
        )) {

            NovaStyle.values[id] =
                NovaStyle.DEFAULTS[id];

            NovaStyle.custom[id] = false;

            NovaStyle.colors[id + 4] =
                0xFFFFFF;

            NovaStyle.rainbow[id + 4] =
                false;

        } else {
            return false;
        }

        NovaClient.save();

        return true;
    }

    private boolean clickEditor(
        double mx,
        double my,
        int x,
        int y
    ) {

        int id = editor;

        if (inside(
            mx, my,
            x + 100, y + 31,
            53, 19
        )) {

            editor = -1;
            return true;
        }

        for (int i = 0; i < 10; i++) {

            if (inside(
                mx, my,
                x + 104 + i * 19,
                y + 80,
                15, 14
            )) {

                NovaStyle.colors[id] =
                    NovaStyle.PRESETS[i];

                NovaStyle.rainbow[id] = false;

                NovaClient.save();

                return true;
            }
        }

        for (int i = 0; i < 3; i++) {

            int ry = y + 104 + i * 23;

            if (inside(
                mx, my,
                x + 149, ry - 3,
                148, 14
            )) {

                int value = (int) Math.round(
                    Math.clamp(
                        (mx - x - 149)
                            / 147.0,
                        0.0,
                        1.0
                    ) * 255
                );

                int shift = (2 - i) * 8;

                int old = NovaStyle.colors[id];

                NovaStyle.colors[id] =
                    (old & ~(255 << shift))
                    | (value << shift);

                NovaStyle.rainbow[id] = false;

                NovaClient.save();

                return true;
            }
        }

        if (inside(
            mx, my,
            x + 102, y + 172,
            198, 20
        )) {

            NovaStyle.rainbow[id] =
                !NovaStyle.rainbow[id];

            NovaClient.save();

            return true;
        }

        return false;
    }

    @Override
    public void onClose() {

        NovaClient.save();

        super.onClose();
    }
}
""")

# ==========================================
# UPDATE MOD METADATA
# ==========================================

metadata_path = (
    root / "src/main/resources/fabric.mod.json"
)

metadata = json.loads(
    metadata_path.read_text(
        encoding="utf-8"
    )
)

metadata["version"] = "0.2.0"

metadata["description"] = (
    "NOVA Visuals - Customization Update"
)

metadata_path.write_text(
    json.dumps(metadata, indent=4),
    encoding="utf-8"
)

# Keep original JAR filename temporarily
# for compatibility with existing GitHub Actions.

print("")
print("======================================")
print("       NOVA VISUALS 0.2.0")
print("======================================")
print("9 categories")
print("16 configurable features")
print("Independent colors")
print("RGB color picker")
print("Right-click settings")
print("Automatic saving")
print("======================================")
print("Project generation complete!")
print("Categories: 8")
print("Features: 16")
print("Project generated successfully!")
print("===================================")
