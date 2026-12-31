package com.elementalblades.registry;

import com.elementalblades.ElementalBlades;
import com.elementalblades.entity.CharacterEntity;
import com.elementalblades.entity.Hero;
import com.elementalblades.item.CharacterEggItem;
import com.elementalblades.material.ModItemTier;
import net.minecraft.entity.EntityClassification;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.MobEntity;
import net.minecraft.entity.ai.attributes.Attributes;
import net.minecraft.item.Item;
import net.minecraft.item.ItemGroup;
import net.minecraft.item.ItemStack;
import net.minecraft.item.SwordItem;
import net.minecraftforge.event.entity.EntityAttributeCreationEvent;
import net.minecraftforge.fml.RegistryObject;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.EnumMap;
import java.util.Map;

public final class ModCharacters {

    public static final DeferredRegister<EntityType<?>> ENTITIES =
            DeferredRegister.create(ForgeRegistries.ENTITIES, ElementalBlades.MOD_ID);
    public static final DeferredRegister<Item> ITEMS =
            DeferredRegister.create(ForgeRegistries.ITEMS, ElementalBlades.MOD_ID);

    public static final ItemGroup TAB = new ItemGroup("elementalblades_characters") {
        @Override
        public ItemStack makeIcon() {
            return new ItemStack(ModItems.BLOOD_ART.get());
        }
    };

    private static final Map<Hero, RegistryObject<EntityType<CharacterEntity>>> TYPES =
            new EnumMap<>(Hero.class);

    static {
        for (Hero hero : Hero.values()) {
            RegistryObject<EntityType<CharacterEntity>> type = ENTITIES.register(hero.id(),
                    () -> EntityType.Builder.<CharacterEntity>of(
                                    (t, w) -> new CharacterEntity(t, w, hero), EntityClassification.CREATURE)
                            .sized(0.6F, 1.95F)
                            .clientTrackingRange(8)
                            .build(hero.id()));
            TYPES.put(hero, type);
            ITEMS.register(hero.id() + "_spawn_egg",
                    () -> new CharacterEggItem(type, new Item.Properties().tab(TAB)));
        }
        blade("zenitsu_blade", 3, -1.4F);
        blade("inosuke_blade", 1, -1.6F);
        blade("shinobu_blade", 0, -1.0F);
        blade("kokushibo_blade", 1, -2.0F);
    }

    private static void blade(String name, int damage, float speed) {
        ITEMS.register(name, () -> new SwordItem(ModItemTier.ELEMENTAL, damage, speed,
                new Item.Properties().tab(ModItemGroup.TAB)));
    }

    public static EntityType<CharacterEntity> type(Hero hero) {
        return TYPES.get(hero).get();
    }

    public static void createAttributes(EntityAttributeCreationEvent event) {
        for (Hero hero : Hero.values()) {
            event.put(type(hero), MobEntity.createMobAttributes()
                    .add(Attributes.MAX_HEALTH, hero.health)
                    .add(Attributes.MOVEMENT_SPEED, hero.speed)
                    .add(Attributes.ATTACK_DAMAGE, hero.damage)
                    .add(Attributes.FOLLOW_RANGE, 32.0D)
                    .add(Attributes.ARMOR, hero.demon ? 6.0D : 4.0D)
                    .build());
        }
    }

    private ModCharacters() {
    }
}
