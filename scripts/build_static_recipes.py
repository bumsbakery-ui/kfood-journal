#!/usr/bin/env python3
"""Build crawlable recipe pages at the original WordPress URLs."""

from __future__ import annotations

import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "assets/data/posts-full.json"
SITE = "https://kfood.bumkok.com"
STATIC_PAGE_LASTMOD = "2026-08-03"
ADSENSE_PUBLISHER_ID = "ca-pub-5699330365644775"
ADSENSE_SLOT_ID = "1340029023"
ADSENSE_LOADER = (
    '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js'
    f'?client={ADSENSE_PUBLISHER_ID}" crossorigin="anonymous"></script>'
)

# Only publish timings stated by the recipes themselves. We deliberately leave
# rating, nutrition and video fields out until first-party values exist.
RECIPE_TIMES = {
    "naengmyeon": {"prepTime": "PT5H30M", "cookTime": "PT4H"},
    "samgyetang": {"prepTime": "PT6H", "cookTime": "PT1H30M"},
    "bulgogi": {"prepTime": "PT1H", "cookTime": "PT4M"},
    "doenjang-jjigae": {"cookTime": "PT23M"},
    "kimchi-jjigae": {"cookTime": "PT23M"},
}

POST_OVERRIDES = {
    "gamjatang": {
        "title": "Gamjatang Recipe: Korean Pork Bone Stew",
        "seo_title": "Gamjatang Recipe: Korean Pork Bone Stew | KFOOD Journal",
        "lastmod": "2026-12-08",
        "excerpt": "Gamjatang with pork spine, potatoes, and napa cabbage. Find the ingredients and stovetop steps for this spicy Korean pork bone stew.",
        "content": """
<p class="wp-block-paragraph">Gamjatang is a spicy Korean pork bone stew with potatoes and greens. This version starts with pork spine and adds napa cabbage and a seasoning paste made with gochugaru and gochujang. <a href="#ingredients">See the ingredients</a> or <a href="#cooking-method">jump to the stovetop steps</a>.</p>
<h2 class="wp-block-heading">Before You Start</h2>
<p class="wp-block-paragraph">The amounts and approximate timings below are inherited from the existing recipe. No owner cooking log was supplied, so the yield, timings, and preparation method have not been independently verified. This page covers the existing stovetop sequence only.</p>
<h2 class="wp-block-heading" id="ingredients">Ingredients</h2>
<ul class="wp-block-list">
<li>3-4 lbs pork spine (cut into 2-3 inch pieces)</li>



<li>4-5 medium potatoes, peeled and quartered</li>



<li>1/2 head napa cabbage, cut into large pieces</li>



<li>1 onion, quartered</li>



<li>6 cloves garlic, minced</li>



<li>2-inch piece ginger, sliced</li>



<li>4-5 dried shiitake mushrooms</li>



<li>2 green onions, chopped</li>
</ul>
<ul class="wp-block-list">
<li>3 tablespoons gochugaru (Korean red pepper flakes)</li>



<li>2 tablespoons gochujang (Korean chili paste)</li>



<li>2 tablespoons soy sauce</li>



<li>1 tablespoon fish sauce</li>



<li>1 tablespoon sesame oil</li>



<li>1 teaspoon black pepper</li>



<li>Salt to taste</li>
</ul>
<ul class="wp-block-list">
<li>2 tablespoons ground perilla seeds (들깨가루)</li>



<li>1 bunch Korean crown daisy (쑥갓)</li>



<li>2 bay leaves</li>



<li>10-12 cups water</li>
</ul>
<h2 class="wp-block-heading" id="cooking-method">Cooking Method</h2>
<ol class="wp-block-list">
<li id="recipe-step-1"><strong>Prepare the bones:</strong> Soak pork spine pieces in cold water in the refrigerator for 2–3 hours, changing the water 2–3 times. Place the bones in a large pot, cover with water, bring to a boil, and boil for 15–20 minutes. Drain and clean the bones under cold water.</li>
<li id="recipe-step-2"><strong>Simmer the broth:</strong> Place the cleaned bones in a large pot. Add the onion, half the garlic, ginger, bay leaves, and dried shiitake mushrooms. Cover with 10–12 cups fresh water. Bring to a boil, then reduce to a gentle simmer for 2–3 hours until the meat is tender. Skim off foam during the first hour.</li>
<li id="recipe-step-3"><strong>Mix the seasoning:</strong> While the bones simmer, mix the gochugaru, gochujang, remaining garlic, soy sauce, fish sauce, and sesame oil. Add the perilla ingredient listed above and mix into a paste.</li>
<li id="recipe-step-4"><strong>Add the vegetables:</strong> Add the potatoes to the simmering broth and cook for 15 minutes. Stir in the seasoning paste. Add the napa cabbage and simmer for another 10 minutes. Add the Korean crown daisy in the last 2–3 minutes. Season with salt and black pepper to taste.</li>
<li id="recipe-step-5"><strong>Serve:</strong> Serve in deep bowls, garnish with chopped green onions, and accompany with steamed rice and banchan.</li>
</ol>
<h2 class="wp-block-heading">Recipe Limits</h2>
<p class="wp-block-paragraph">This recipe needs advance preparation and a long simmer. The existing method adds potatoes before cabbage and finishes with crown daisy; the times are approximate, not a tested schedule. Pressure-cooker and slow-cooker timings are not provided because no verified appliance instructions accompany this recipe. No tasting result, nutrition figures, or health benefits are claimed.</p>
<h2 class="wp-block-heading">Plan the Meal</h2>
<p class="wp-block-paragraph">For pantry planning, see the <a href="/korean-cooking-for-beginners/">Korean cooking guide for beginners</a>. Compare the methods for <a href="/galbitang/">galbitang, Korean beef rib soup</a>, and <a href="/yukgaejang/">yukgaejang, spicy Korean beef soup</a>.</p>
<figure class="wp-block-image size-full is-resized"><img loading="lazy" decoding="async" width="541" height="360" src="/assets/post-images/2025/06/Gamjatang-1.png" alt="Gamjatang 1" class="wp-image-296" style="width:730px;height:auto" /></figure>
<figure class="wp-block-image size-full is-resized"><img loading="lazy" decoding="async" width="541" height="360" src="/assets/post-images/2025/06/Gamjatang-2.png" alt="Gamjatang 2" class="wp-image-297" style="width:730px;height:auto" /></figure>
<figure class="wp-block-image size-full is-resized"><img loading="lazy" decoding="async" width="600" height="400" src="/assets/post-images/2025/06/Gamjatang-3.png" alt="Gamjatang 3" class="wp-image-298" style="width:730px;height:auto" /></figure>""",
    },
    "miyeokguk": {
        "title": "Miyeokguk Recipe",
        "seo_title": "Miyeokguk Recipe (Korean Seaweed Soup) | KFOOD Journal",
        "lastmod": "2026-10-08",
        "excerpt": "Make miyeokguk with dried seaweed, sliced beef, and a simple broth. Follow the soaking, simmering, and seasoning steps, with notes on recipe verification limits.",
        "content": """
<p class="wp-block-paragraph">Miyeokguk is Korean seaweed soup. This version combines dried miyeok, sliced beef, sesame oil, garlic, and soy sauce. Start by soaking and rinsing the seaweed, then cook it with the beef before adding the soup liquid.</p>
<h2 class="wp-block-heading">Before You Start</h2>
<p class="wp-block-paragraph">Check the dried seaweed package for preparation instructions and leave room for it to expand. The ingredient amounts and approximate timings below come from the existing recipe. No owner cooking log was supplied, so the soaked volume, serving yield, and timings have not been independently verified for this batch.</p>
<h2 class="wp-block-heading">Ingredients</h2>
<ul class="wp-block-list">
<li>1 oz dried miyeok (Korean seaweed)</li>
<li>8 cups water or beef stock</li>
<li>8 oz beef brisket or chuck, thinly sliced</li>
<li>2 tablespoons sesame oil</li>
<li>2 tablespoons soy sauce</li>
<li>1 tablespoon minced garlic</li>
<li>Salt to taste</li>
<li>2 green onions, chopped</li>
<li>1 tablespoon fish sauce, optional</li>
<li>White pepper to taste</li>
<li>Cooked rice for serving</li>
</ul>
<h2 class="wp-block-heading">Cooking Method</h2>
<ol class="wp-block-list">
<li id="recipe-step-1"><strong>Soak and prepare the seaweed:</strong> Soak the dried miyeok in cold water until pliable, following the package instructions. The existing recipe suggests about 30 minutes. Drain, rinse thoroughly, gently squeeze out excess water, and cut long strands into bite-sized pieces.</li>
<li id="recipe-step-2"><strong>Cook the beef and garlic:</strong> Heat the sesame oil in a large pot over medium heat. Add the sliced beef and cook until browned; the existing recipe suggests 2–3 minutes. Add the minced garlic and stir for about 30 seconds until fragrant.</li>
<li id="recipe-step-3"><strong>Add the seaweed:</strong> Add the prepared seaweed to the beef and stir-fry for 2–3 minutes. Add the soy sauce and mix well.</li>
<li id="recipe-step-4"><strong>Simmer the soup:</strong> Add 8 cups of water or beef stock, bring to a boil, and reduce to medium-low heat. Simmer until the seaweed is tender and the beef is cooked through; the existing recipe suggests 15–20 minutes. Add the optional fish sauce, then season with salt and white pepper to taste.</li>
<li id="recipe-step-5"><strong>Serve:</strong> Ladle the soup into bowls, garnish with chopped green onions, and serve with cooked rice.</li>
</ol>
<h2 class="wp-block-heading">Texture and Seasoning</h2>
<p class="wp-block-paragraph">Check the seaweed texture before finishing the soup. If the strands remain firm, continue simmering and check again. Taste before adding salt: soy sauce, fish sauce, and prepared stock can all contribute seasoning. Water and beef stock are alternatives in the existing recipe; choose the liquid before adjusting the final seasoning.</p>
<h2 class="wp-block-heading">Recipe Notes and Limits</h2>
<p class="wp-block-paragraph">This edit preserves the existing ingredient amounts and cooking sequence while removing unsupported personal stories and health claims. The previous dry-to-soaked volume estimate is omitted because no preparation record supports it. This page does not claim a tested yield, tasting result, or nutrition figures.</p>
<h2 class="wp-block-heading">Plan the Meal</h2>
<p class="wp-block-paragraph">Prepare the seaweed before starting the beef, and keep the rice ready for serving. For pantry planning, see the <a href="/korean-cooking-for-beginners/">Korean cooking guide for beginners</a>. Compare other soup bases in <a href="/kongnamul-gukbap/">kongnamul gukbap, Korean bean sprout soup with rice</a>, and <a href="/doenjang-jjigae/">doenjang jjigae, soybean paste stew</a>.</p>
<figure class="wp-block-image size-full is-resized"><img loading="lazy" decoding="async" width="300" height="168" src="/assets/post-images/2025/06/Miyeokguk-4.png" alt="Miyeokguk 1" class="wp-image-290" style="width:730px;height:auto"/></figure>
<figure class="wp-block-image size-full is-resized"><img loading="lazy" decoding="async" width="686" height="386" src="/assets/post-images/2025/06/Miyeokguk-2.png" alt="Miyeokguk 2" class="wp-image-291" style="width:730px;height:auto" /></figure>
<figure class="wp-block-image size-full"><img loading="lazy" decoding="async" width="750" height="545" src="/assets/post-images/2025/06/Miyeokguk-1.png" alt="Miyeokguk 3" class="wp-image-292" /></figure>""",
    },
    "kongguksu": {
        "title": "Kongguksu Recipe",
        "seo_title": "Kongguksu Recipe | KFOOD Journal",
        "lastmod": "2026-09-08",
        "excerpt": "Cook soaked soybeans, cool, then blend. Make kongguksu with the original ingredient amounts, a cooked-bean option, and broth and noodle steps.",
        "content": """
<p class="wp-block-paragraph">For kongguksu, first check whether your soybeans are dried or already cooked. <strong>Do not blend soybeans that have only been soaked. Cook them first, then cool them before blending.</strong> This recipe separates those two preparation routes and explains how to prepare the chilled soybean broth and noodles.</p>

<h2 class="wp-block-heading">Before You Start</h2>
<p class="wp-block-paragraph">Use either 1 cup dried soybeans or 2 cups already cooked soybeans, not both. These are the inherited recipe's alternatives, not a verified dry-to-cooked yield conversion. The 4–5 cups of cold water below are for blending and adjusting the broth; soaking, cooking, and rinsing water are separate. This English version retains 8 oz noodles, while the Korean version retains its original 200g; those amounts are not presented as equivalent.</p>

<h2 class="wp-block-heading">Ingredients</h2>
<ul class="wp-block-list">
<li>1 cup dried soybeans or 2 cups already cooked soybeans</li>
<li>4–5 cups ice-cold water — for the broth</li>
<li>1 teaspoon salt — adjust to taste</li>
<li>1 tablespoon toasted sesame seeds</li>
<li>1/2 teaspoon sugar — optional</li>
<li>8 oz thin wheat noodles (somyeon)</li>
<li>Ice cubes</li>
<li>1 cucumber — julienned</li>
<li>2 cherry tomatoes — halved</li>
<li>1 hard-boiled egg — sliced</li>
<li>Toasted sesame seeds — for sprinkling</li>
<li>A pinch of black sesame seeds — optional</li>
</ul>

<h2 class="wp-block-heading">Cooking Method</h2>
<ol class="wp-block-list">
<li id="recipe-step-1"><strong>Prepare the beans:</strong> If using 1 cup dried soybeans, rinse and soak them overnight in plenty of water. If using 2 cups already cooked soybeans, prepare them according to the product's storage and serving instructions and skip the dried-bean soaking and cooking stages.</li>
<li id="recipe-step-2"><strong>Dried-bean route — cook:</strong> Drain and rinse the soaked soybeans, then put them in a saucepan with enough fresh water to cover them. Bring to a boil, adjust the heat to prevent boiling over, and continue cooking until the beans are cooked through. Do not blend soybeans that have only been soaked. The time depends on the beans and cooking conditions, so no fixed cooking time is claimed for this inherited batch.</li>
<li id="recipe-step-3"><strong>Dried-bean route — cool:</strong> Drain the cooked beans, cool them in cold water, and drain again. Let the beans cool before blending; do not put hot beans in a sealed blender.</li>
<li id="recipe-step-4"><strong>Blend the broth:</strong> Put the cooked and cooled beans, or the prepared already cooked beans, in a blender with 4 cups of ice-cold water. Blend until smooth, checking for remaining lumps. Work in batches if needed and follow the blender's capacity and operating instructions.</li>
<li id="recipe-step-5"><strong>Adjust consistency and seasoning:</strong> For a smoother broth, pass it through a fine sieve or cheesecloth. If too thick, gradually add cold water within the total 4–5 cup broth allowance. Have 1 teaspoon salt and 1 tablespoon toasted sesame seeds ready and season to taste. Use the optional 1/2 teaspoon sugar only if you want sweetness.</li>
<li id="recipe-step-6"><strong>Chill the broth:</strong> Transfer to a clean container and chill in the refrigerator. Keep the broth refrigerated while preparing the noodles and combine them just before eating.</li>
<li id="recipe-step-7"><strong>Cook the noodles:</strong> Bring a separate pot of water to a boil and cook 8 oz somyeon according to the package instructions. Rinse the cooked noodles in cold water to cool them, then drain well.</li>
<li id="recipe-step-8"><strong>Assemble and serve:</strong> Place the noodles in a bowl. Stir any settled solids back into the cold broth and pour it over the noodles. Add the cucumber, tomatoes, and hard-boiled egg; sprinkle with toasted sesame seeds and optional black sesame seeds. Add ice while checking the broth consistency and serve immediately.</li>
</ol>

<h2 class="wp-block-heading">Consistency and Bean Choices</h2>
<p class="wp-block-paragraph">Drain the noodles well and avoid adding all 5 cups of water and the ice at once, so you can adjust the broth gradually. Straining produces a smoother texture but removes some solids and changes the amount and consistency. Dried soybeans require soaking and cooking; already cooked beans simplify preparation, but check their seasoning and moisture before using them.</p>

<figure class="wp-block-image"><img loading="lazy" decoding="async" width="540" height="360" src="/assets/post-images/2025/05/Kongguksu-2.png" alt="A bowl of kongguksu with toppings"></figure>

<h2 class="wp-block-heading">Sources and Verification Limits</h2>
<p class="wp-block-paragraph">The cook-then-cool-before-blending sequence is supported by <a href="https://www.maangchi.com/recipe/kongguksu">Maangchi's kongguksu recipe</a> and <a href="https://www.koreanbapsang.com/kongguksu-chilled-soy-milk-noodle-soup/">Korean Bapsang's kongguksu recipe</a>, checked on September 8, 2026. Their conditions and timings differ, so those timings have not been copied into this batch.</p>
<p class="wp-block-paragraph">The existing ingredient amounts are retained, with the missing cooking stage restored. No owner cooking log was supplied, so this page does not claim a verified yield, fixed cooking time, or tasting result. No nutrition figures or health-benefit claims have been added.</p>

<h2 class="wp-block-heading">Plan the Meal</h2>
<p class="wp-block-paragraph">Check which type of beans you have, prepare the broth first, and keep it cold while you cook the noodles shortly before serving. For a hot noodle dish, see <a href="/kalguksu/">kalguksu</a>; for meal planning, use the <a href="/korean-cooking-for-beginners/">Korean cooking starter guide</a>.</p>
""",
    },
    "kongguksu-2": {
        "title": "콩국수 레시피",
        "seo_title": "콩국수 레시피 | KFOOD Journal",
        "lastmod": "2026-09-08",
        "excerpt": "마른 콩은 불린 뒤 삶고 식혀서 갈아주세요. 콩국수의 기존 재료량, 삶은 콩 선택지, 콩국물 농도와 소면 준비 순서를 정리했습니다.",
        "content": """
<p class="wp-block-paragraph">콩국수를 준비할 때 먼저 구분할 것은 마른 콩과 이미 삶은 콩입니다. <strong>마른 콩은 불리기만 한 상태로 갈지 말고, 먼저 삶아 익힌 뒤 식혀서 갈아주세요.</strong> 아래에서는 두 재료의 준비 경로를 나누고, 콩국물과 소면을 따로 준비하는 순서로 설명합니다.</p>

<h2 class="wp-block-heading">먼저 확인할 기준</h2>
<p class="wp-block-paragraph">메주콩 1컵과 삶은 콩 2컵은 기존 글의 대체 선택지이므로 둘 다 넣지 않습니다. 마른 콩을 삶았을 때의 정확한 부피나 완성 수율이 검증된 환산식은 아닙니다. 차가운 물 4–5컵은 갈기와 농도 조절에 쓰는 양이며, 불리기·삶기·헹굼용 물은 별도로 준비합니다.</p>

<h2 class="wp-block-heading">재료</h2>
<ul class="wp-block-list">
<li>마른 메주콩 1컵 또는 이미 삶은 콩 2컵</li>
<li>차가운 물 4–5컵 — 콩국물용</li>
<li>소금 1작은술 — 기호에 따라 조절</li>
<li>볶은 깨 1큰술</li>
<li>설탕 1/2작은술 — 선택사항</li>
<li>소면 200g</li>
<li>얼음</li>
<li>오이 1개 — 채 썰기</li>
<li>방울토마토 2개 — 반으로 자르기</li>
<li>삶은 달걀 1개 — 슬라이스</li>
<li>볶은 깨 — 뿌리기용</li>
<li>검은깨 약간 — 선택사항</li>
</ul>

<h2 class="wp-block-heading">콩국수 조리 방법</h2>
<ol class="wp-block-list">
<li id="recipe-step-1"><strong>콩 준비:</strong> 마른 메주콩 1컵을 사용하는 경우 씻어 넉넉한 물에 하룻밤 불립니다. 이미 삶은 콩 2컵을 사용하는 경우에는 제품의 보관·섭취 안내에 맞게 준비하고, 마른 콩을 불리고 삶는 과정을 건너뜁니다.</li>
<li id="recipe-step-2"><strong>마른 콩 경로 — 삶기:</strong> 불린 콩의 물을 버리고 헹군 뒤 냄비에 넣습니다. 콩이 잠길 만큼 새 물을 붓고 끓입니다. 끓기 시작하면 넘치지 않게 불을 조절하면서 콩 속까지 익도록 삶습니다. 불리기만 한 콩을 그대로 갈지 마세요. 콩의 상태와 조리 조건에 따라 필요한 시간이 달라지므로 이 글에서는 고정 삶기시간을 제시하지 않습니다.</li>
<li id="recipe-step-3"><strong>마른 콩 경로 — 식히기:</strong> 삶은 콩을 건져 찬물로 식히고 물기를 뺍니다. 뜨거운 콩을 밀폐형 믹서에 넣지 말고, 식힌 다음 갈기 단계로 넘어갑니다.</li>
<li id="recipe-step-4"><strong>콩국물 갈기:</strong> 삶아서 식힌 콩 또는 준비한 삶은 콩과 차가운 물 4컵을 믹서에 넣어 곱게 갑니다. 한 번에 들어가지 않으면 나누어 갈고, 덩어리가 남는지 확인합니다. 제품의 최대 용량과 사용 안내를 지킵니다.</li>
<li id="recipe-step-5"><strong>농도와 간 맞추기:</strong> 더 매끈한 국물을 원하면 체나 면포로 거릅니다. 너무 되직하면 콩국물용 물의 총량 4–5컵 범위에서 조금씩 더합니다. 소금 1작은술과 볶은 깨 1큰술을 준비해 기호에 맞게 넣고, 단맛을 원할 때만 설탕 1/2작은술을 사용합니다.</li>
<li id="recipe-step-6"><strong>차갑게 준비:</strong> 콩국물은 깨끗한 용기에 담아 냉장고에서 차게 둡니다. 면을 준비하는 동안에도 냉장 보관하고, 국물과 면은 먹기 직전에 합칩니다.</li>
<li id="recipe-step-7"><strong>소면 삶기:</strong> 별도 냄비에 물을 끓이고 소면 200g을 포장지 안내에 따라 삶습니다. 삶은 면은 찬물에 헹궈 식힌 뒤 물기를 충분히 뺍니다.</li>
<li id="recipe-step-8"><strong>담아내기:</strong> 그릇에 면을 담고 가라앉은 내용물이 섞이도록 저은 차가운 콩국물을 붓습니다. 오이, 방울토마토, 삶은 달걀을 올리고 볶은 깨와 선택한 검은깨를 뿌립니다. 얼음은 농도를 보면서 더하고 바로 먹습니다.</li>
</ol>

<h2 class="wp-block-heading">농도와 준비 방식의 차이</h2>
<p class="wp-block-paragraph">콩국물이 묽어지는 것을 막으려면 면의 물기를 빼고, 처음부터 물 5컵과 얼음을 모두 넣지 않는 편이 조절하기 쉽습니다. 체에 거르면 더 매끈해지지만 걸러지는 고형분 때문에 양과 농도가 달라질 수 있습니다. 마른 콩은 불리기와 삶기가 필요하고, 이미 삶은 콩은 준비가 간단하지만 제품의 간과 수분 상태를 확인해야 합니다.</p>

<figure class="wp-block-image"><img loading="lazy" decoding="async" width="540" height="360" src="/assets/post-images/2025/05/Kongguksu-2.png" alt="콩국수와 고명을 담은 그릇"></figure>

<h2 class="wp-block-heading">참고 자료와 확인 범위</h2>
<p class="wp-block-paragraph">불린 콩을 삶고 식힌 다음 간다는 순서는 <a href="https://www.maangchi.com/recipe/kongguksu">Maangchi의 콩국수 레시피</a>와 <a href="https://www.koreanbapsang.com/kongguksu-chilled-soy-milk-noodle-soup/">Korean Bapsang의 콩국수 레시피</a>에서 확인했습니다. 두 자료의 조리 조건과 시간이 달라 그 수치를 이 배합에 그대로 적용하지 않았습니다. 자료 확인일은 2026년 9월 8일입니다.</p>
<p class="wp-block-paragraph">기존 재료량을 유지하면서 빠진 조리 단계를 보완했습니다. 작성자의 실조리 기록이 제공되지 않아 정확한 완성 수율, 고정 조리시간, 시식 결과를 검증 완료로 표시하지 않습니다. 영양 수치나 건강 효능도 추가하지 않습니다.</p>

<h2 class="wp-block-heading">재료에 따른 준비 순서</h2>
<p class="wp-block-paragraph">먼저 가진 콩이 마른 콩인지 이미 삶은 콩인지 확인하세요. 그다음 콩국물부터 준비해 차게 두고 면은 먹기 직전에 삶으면 준비 순서를 나누기 쉽습니다. 다른 면 요리는 <a href="/kalguksu-kr/">칼국수 레시피</a>, 한식 준비의 기본은 <a href="/ko/korean-cooking-for-beginners/">한식 입문 안내</a>를 참고하세요.</p>
""",
    },
    "gimbab": {
        "title": "Gimbab Recipe",
        "seo_title": "Gimbab Recipe (Korean Seaweed Rice Rolls) | KFOOD",
        "excerpt": (
            "Make Korean gimbab (gimbap) with sesame-seasoned rice, egg, vegetables and pickled radish. "
            "See what to buy and how to roll and slice it."
        ),
        "lastmod": "2026-12-21",
        "replacements": [
            (
                '<p class="wp-block-paragraph">Hello everyone! Today I&#8217;d like to share the secrets to making delicious gimbab, one of Korea&#8217;s most beloved and versatile foods. While gimbab might seem simple to make, there are several key techniques that can transform your homemade rolls from good to exceptional. Let&#8217;s dive in!</p>',
                '<p class="wp-block-paragraph">Gimbab, also spelled gimbap, is a Korean seaweed roll filled with seasoned rice. This version uses sesame oil, egg, carrot, cucumber, yellow pickled radish, and ham or fish cake. See the <a href="#ingredients">ingredient list</a> or skip to <a href="#rolling">how to roll and slice the gimbab</a>.</p>',
            ),
            (
                '<h2 class="wp-block-heading">🍚 Basic Ingredients (Serves 4-5)</h2>',
                '<h2 class="wp-block-heading" id="ingredients">🍚 Basic Ingredients (Serves 4-5)</h2>',
            ),
            (
                '<h2 class="wp-block-heading">👩‍🍳 Rolling the Gimbap</h2>',
                '<h2 class="wp-block-heading" id="rolling">👩‍🍳 Rolling the Gimbap</h2>',
            ),
        ],
    },
    "sundubu-jjigae": {
        "title": "Sundubu Jjigae Recipe: Korean Soft Tofu Stew",
        "seo_title": "Sundubu Jjigae Recipe: Soft Tofu Stew | KFOOD",
        "lastmod": "2026-12-15",
        "excerpt": (
            "Make sundubu jjigae with soft tofu, gochugaru, shellfish, and optional beef, "
            "with practical heat control, substitutions, and food-safety notes."
        ),
        "replacements": [
            (
                "<h2 class=\"wp-block-heading\">Ingredients (Serves 2)</h2>",
                "<h2 class=\"wp-block-heading\" id=\"ingredients\">Ingredients (Serves 2)</h2>",
            ),
            (
                "<h2 class=\"wp-block-heading\">Preparation Method</h2>",
                "<h2 class=\"wp-block-heading\" id=\"cooking-method\">Preparation Method</h2>",
            ),
            (
                "<p class=\"wp-block-paragraph\">Hello everyone! This is Kfood Journal. Today, we&#8217;re introducing Sundubu-jjigae, a beloved Korean stew that perfectly balances the silky smoothness of soft tofu with the bold spiciness of Korean chili flakes. This comforting dish warms both body and soul, especially during cold winter months.</p>",
                "<p class=\"wp-block-paragraph\">Sundubu jjigae is a spicy Korean stew made with soft tofu. This version uses clams and small mussels, with ground beef as an option. Add the tofu in large pieces near the end so it holds together. See the <a href=\"#ingredients\">ingredient list</a> or jump to the <a href=\"#cooking-method\">stovetop steps</a>.</p>",
            ),
            (
                "<h2 class=\"wp-block-heading\">The History of Sundubu-jjigae: From Home Kitchens to Global Sensation</h2>",
                "<h2 class=\"wp-block-heading\">What Defines This Sundubu Jjigae</h2>",
            ),
            (
                "<p class=\"wp-block-paragraph\">Sundubu-jjigae has its roots in traditional Korean home cooking, where freshly made soft tofu was celebrated for its delicate texture and nutritional benefits. The dish gained tremendous popularity in the 1980s and 1990s, with specialized restaurants called &#8220;Sundubu-jip&#8221; emerging throughout Korea. It has since become a staple in Korean communities abroad, particularly in Los Angeles&#8217; Koreatown. Recently, with the global rise of Korean culture, Sundubu-jjigae has captivated international palates as one of Korea&#8217;s most beloved culinary exports.</p>",
                "<p class=\"wp-block-paragraph\">The recipe uses soft tofu for its delicate texture and builds the broth with garlic, soup soy sauce, gochugaru, shellfish, and optional beef. Because the shellfish and fish sauce both add salt, taste the broth near the end before adding extra salt.</p>",
            ),
            (
                "<h2 class=\"wp-block-heading\">5 Golden Secrets for Perfect Sundubu-jjigae</h2>",
                "<h2 class=\"wp-block-heading\">Five Checks While Cooking</h2>",
            ),
            (
                "<li><strong>Use Fresh Soft Tofu</strong>: If possible, use homemade or freshly made soft tofu. The silky texture is the highlight of this dish.</li>",
                "<li><strong>Choose soft tofu</strong>: Use a package labeled soft or extra-soft tofu and handle it in large pieces so it does not disappear into the broth.</li>",
            ),
            (
                "<li><strong>Leverage Shellfish Umami</strong>: Clams and mussels add natural depth and seafood flavor to the broth. Ensure they&#8217;re properly cleaned to avoid any sand.</li>",
                "<li><strong>Clean the shellfish</strong>: Rinse and purge shellfish as appropriate for the product so sand does not enter the broth.</li>",
            ),
            (
                "<li><strong>Use a Stone Pot</strong>: A traditional ttukbaegi (stone pot) or earthenware pot retains heat longer, keeping the stew bubbling hot throughout the meal.</li>",
                "<li><strong>Use a suitable pot</strong>: A Korean earthenware ttukbaegi retains heat, but a small saucepan also works. Follow the cookware maker&#8217;s direct-heat instructions.</li>",
            ),
            (
                "<li><strong>Timing the Red Pepper Flakes</strong>: Briefly toast the gochugaru in oil for a nutty aroma, but be careful not to burn it as it can develop a bitter taste.</li>",
                "<li><strong>Watch the gochugaru</strong>: Stir it briefly over moderate heat and add the liquid promptly if it darkens quickly; scorched chili makes the broth bitter.</li>",
            ),
            (
                "<li><strong>Add the Egg Last</strong>: The egg is best enjoyed when still soft and partially cooked. Add it just before serving.</li>",
                "<li><strong>Handle the egg safely</strong>: Add it near the end and cook until the white and yolk are firm, or use a pasteurized egg if serving it undercooked.</li>",
            ),
            (
                "<li>Serve immediately while bubbling hot, allowing the egg to cook to a soft consistency at the table.</li>",
                "<li>Keep the stew at a simmer until the egg white and yolk are firm, then serve carefully because the pot remains hot.</li>",
            ),
            (
                "<p class=\"wp-block-paragraph\">Sundubu-jjigae is traditionally served in a hot stone pot or earthenware bowl, brought bubbling to the table. It&#8217;s typically enjoyed with rice and accompanied by banchan (side dishes) such as kimchi or pickled vegetables. For a more substantial meal, pair it with a simple Korean pancake like pajeon (green onion pancake) or kimchijeon (kimchi pancake). On cold days, pairing with soju or makgeolli creates a warming combination that&#8217;s perfect for chasing away the chill. The level of spiciness can be adjusted by varying the amount of chili flakes or adding fresh chili peppers.</p>",
                "<p class=\"wp-block-paragraph\">Serve the stew with rice and optional banchan such as kimchi or pickled vegetables. Adjust the heat with the amount of gochugaru and fresh chili, but reduce one at a time so the seasoning remains easy to judge.</p>",
            ),
            (
                "<h2 class=\"wp-block-heading\">A Bowl of Warmth, Sundubu-jjigae&#8217;s Embrace</h2>",
                "<h2 class=\"wp-block-heading\">What This Version Has and Has Not Verified</h2>",
            ),
            (
                "<p class=\"wp-block-paragraph\">A bowl of Sundubu-jjigae is more than just food—it&#8217;s a warm embrace of Korean care and wisdom that soothes both body and soul. The harmonious meeting of silky soft tofu and spicy broth offers a moment of pure culinary pleasure, a brief respite from the busyness of everyday life. On a cold winter day, what could be more comforting than sharing a steaming pot of Sundubu-jjigae with those you love?</p>",
                "<p class=\"wp-block-paragraph\">This inherited recipe preserves its ingredient list and basic cooking order. KFOOD Journal has not received an owner cooking log confirming the exact yield, heat level, or result, so the page is not labeled kitchen-tested. Use the visible cues in the method and adjust seasoning to the ingredients in your pot.</p>",
            ),
            (
                "<p class=\"wp-block-paragraph\">#KoreanFood #Sundubu #SpicyStew #WinterFood #HealthyEating #ComfortFood #KfoodJournal</p>",
                "<p class=\"wp-block-paragraph\">For a first attempt, prepare every ingredient before heating the oil. This makes it easier to add liquid before the gochugaru scorches.</p>",
            ),
        ],
        "append": """
<h2 class="wp-block-heading">Troubleshooting</h2>
<ul class="wp-block-list">
<li><strong>The broth tastes bitter:</strong> The gochugaru may have scorched. Use moderate heat and add the stock immediately after a brief stir.</li>
<li><strong>The tofu breaks apart:</strong> Add it in large pieces after the broth is seasoned, then stir around rather than through the tofu.</li>
<li><strong>The broth is too salty:</strong> Use either fish sauce or extra salt first, then taste after the shellfish opens before adding more.</li>
<li><strong>The stew seems thin:</strong> Let the broth simmer before adding the tofu instead of extending the final boil, which can break the tofu.</li>
</ul>

<h2 class="wp-block-heading">Food Safety and Storage</h2>
<p class="wp-block-paragraph">USDA guidance recommends cooking eggs until both the white and yolk are firm; use pasteurized eggs or egg products if serving eggs raw or undercooked. Refrigerate leftovers within two hours, use them within three to four days, and reheat them to 165°F (74°C).</p>

<h2 class="wp-block-heading">Sources and Verification Limit</h2>
<p class="wp-block-paragraph">Egg handling follows the <a href="https://www.fsis.usda.gov/food-safety/safe-food-handling-and-preparation/eggs/shell-eggs-farm-table">USDA shell egg guidance</a>, and storage follows the <a href="https://www.fsis.usda.gov/food-safety/safe-food-handling-and-preparation/food-safety-basics/leftovers-and-food-safety">USDA leftovers guidance</a>. This inherited recipe is not described as kitchen-tested because no owner cooking log was supplied for this review.</p>

<p class="wp-block-paragraph">New to Korean cooking? Start with the <a href="/korean-cooking-for-beginners/">Korean cooking starter plan</a>, then compare this method with <a href="/kimchi-jjigae/">kimchi jjigae</a> or <a href="/doenjang-jjigae/">doenjang jjigae</a>.</p>
""",
    },
    "dolsot-bibimbap": {
        "title": "Dolsot Bibimbap Recipe: Crispy Rice in a Korean Stone Bowl",
        "seo_title": "Dolsot Bibimbap Recipe: Crispy Rice | KFOOD Journal",
        "lastmod": "2026-08-13",
        "excerpt": (
            "Make dolsot bibimbap with seasoned vegetables, rice, egg, and gochujang, "
            "plus practical steps for a crisp nurungji crust and safe stone-bowl handling."
        ),
        "replacements": [
            (
                "<p class=\"wp-block-paragraph\">Hey there, Kfood Journal fans! Today we&#8217;re diving into one of Korea&#8217;s most beloved culinary treasures – Dolsot Bibimbap. That sizzling rice dish that arrives at your table still crackling and popping in a scorching hot stone bowl. It&#8217;s not just a meal; it&#8217;s a performance, a tradition, and honestly, pure comfort in a bowl.</p>",
                "<p class=\"wp-block-paragraph\">Dolsot bibimbap combines rice, seasoned vegetables, egg, and gochujang in a heated stone bowl. The crisp layer of rice at the bottom is called nurungji. Drain the vegetables well and let the rice brown against the lightly oiled bowl before you mix it. If you don’t own a stone bowl, follow the <a href=\"#skillet-method\">cast-iron skillet method</a> below.</p>",
            ),
            (
                "<h2 class=\"wp-block-heading\">The History: Royal Origins and Winter Comfort</h2>",
                "<h2 class=\"wp-block-heading\">What the Stone Bowl Changes</h2>",
            ),
            (
                "<p class=\"wp-block-paragraph\">Dolsot Bibimbap sets itself apart from regular bibimbap by being served in a blazing hot stone bowl (dolsot) that continues cooking your food right at the table. While different regions like Jeonju and Jinju have their own signature bibimbap styles, the stone bowl method gained massive popularity particularly during Korea&#8217;s frigid winters – because who doesn&#8217;t want a meal that keeps itself warm?</p>",
                "<p class=\"wp-block-paragraph\">Unlike regular bibimbap, this version continues to cook after the rice enters the heated bowl. Residual heat keeps the dish hot and can crisp the rice where it touches the oiled surface. The result depends on the bowl, stove, rice temperature, and moisture in the toppings.</p>",
            ),
            (
                "<p class=\"wp-block-paragraph\">Some food historians believe it evolved from &#8220;Gujeolpan,&#8221; a royal court dish from the Joseon Dynasty. Either way, it beautifully reflects Korean food philosophy – harmoniously bringing together multiple ingredients in a single vessel.</p>",
                "<p class=\"wp-block-paragraph\">The exact origin of the modern stone-bowl presentation is not settled. What matters in the kitchen is the method: a well-heated bowl keeps the meal hot and creates the crisp rice layer called nurungji.</p>",
            ),
            (
                "<li>At restaurants, your bowl arrives pre-heated to around 350-400°F</li>",
                "<li>At restaurants, the bowl arrives extremely hot; exact temperatures vary by bowl and stove.</li>",
            ),
            (
                "<li>If making at home, preheat your stone bowl on medium heat for 5-7 minutes</li>",
                "<li>At home, warm the bowl gradually according to its manufacturer’s direct-heat instructions.</li>",
            ),
            (
                "<li>Patience is key! Don&#8217;t mix everything immediately – let the rice develop that beautiful crust for 1-2 minutes</li>",
                "<li>Before mixing, listen for a steady sizzle and check whether rice at the edge has begun to turn crisp. The time varies by bowl and heat source.</li>",
            ),
            (
                "<h2 class=\"wp-block-heading\">5 Key Points for Perfect Dolsot Bibimbap</h2>",
                "<h2 class=\"wp-block-heading\">Five Checks for a Crisp Rice Layer</h2>",
            ),
            (
                "<li><strong>Proper preheating</strong>: A thoroughly heated stone bowl is non-negotiable for great nurungji.</li>",
                "<li><strong>Gradual preheating</strong>: Follow the bowl maker’s heat instructions and avoid sudden temperature changes.</li>",
            ),
            (
                "<li><strong>Sesame oil magic</strong>: Don&#8217;t skimp on quality sesame oil – it&#8217;s the secret flavor enhancer.</li>",
                "<li><strong>Oil coverage</strong>: Brush a thin, even film over the cooking surface so the rice can crisp without becoming greasy.</li>",
            ),
            (
                "<h2 class=\"wp-block-heading\">Regional Variations &amp; Creative Twists</h2>",
                "<h2 class=\"wp-block-heading\">Topping Options and Their Tradeoffs</h2>",
            ),
            (
                "<h3 class=\"wp-block-heading\">Jeonju Style</h3>",
                "<h3 class=\"wp-block-heading\">Raw or Cooked Beef</h3>",
            ),
            (
                "<li>Famous for using raw beef (yukhoe)</li>",
                "<li>Raw beef requires an appropriate source and careful handling; cooked bulgogi is the simpler home option.</li>",
            ),
            (
                "<li>Relies on rich beef broth rather than heavy sesame oil</li>",
                "<li>Using broth to cook the rice adds flavor but also adds moisture, which can reduce crisping.</li>",
            ),
            (
                "<li>Generous with the bean sprouts</li>",
                "<li>Bean sprouts should be cooked and drained before they go into the bowl.</li>",
            ),
            (
                "<h3 class=\"wp-block-heading\">Seoul Style</h3>",
                "<h3 class=\"wp-block-heading\">Meat and Vegetable Choices</h3>",
            ),
            (
                "<li>Often features sautéed bulgogi or chicken</li>",
                "<li>Use cooked bulgogi, cooked chicken, or omit meat.</li>",
            ),
            (
                "<li>Incorporates a wider variety of seasonal vegetables</li>",
                "<li>Choose a few vegetables with contrasting texture and drain each one well.</li>",
            ),
            (
                "<li>More liberal with the sesame oil</li>",
                "<li>Add sesame oil sparingly at first; more can be mixed in at the table.</li>",
            ),
            (
                "<h3 class=\"wp-block-heading\">Gangwon Province Style</h3>",
                "<h3 class=\"wp-block-heading\">Grain and Greens</h3>",
            ),
            (
                "<li>Highlights foraged mountain vegetables</li>",
                "<li>Use only correctly identified, food-safe greens and cook them as required.</li>",
            ),
            (
                "<li>Sometimes uses rice mixed with buckwheat</li>",
                "<li>Mixed grains can be used, but their moisture and texture change the crust.</li>",
            ),
            (
                "<li>Prefers an extra-crispy nurungji layer</li>",
                "<li>For a firmer crust, use warm rice with a dry surface and wait for browning before mixing.</li>",
            ),
            (
                "<li><strong>Far-infrared emission</strong>: The stone actually emits rays that enhance the natural flavors of your food.</li>",
                "<li><strong>Steady residual heat</strong>: The heavy bowl continues cooking the rice after it leaves the burner.</li>",
            ),
            (
                "<p class=\"wp-block-paragraph\">The stone bowl isn&#8217;t just for show – it&#8217;s a piece of culinary engineering that Korean cooks have perfected over centuries. Usually made from granite or basalt, these bowls offer some serious cooking advantages:</p>",
                "<p class=\"wp-block-paragraph\">A heavy bowl stores heat and transfers it to the rice after assembly. Materials and direct-heat ratings vary, so identify the cookware and follow its instructions rather than assuming every stone bowl works on every stove.</p>",
            ),
            (
                "<li><strong>Nurungji creation</strong>: That magical crispy rice layer that forms where rice meets stone – Korea&#8217;s answer to paella&#8217;s socarrat.</li>",
                "<li><strong>Nurungji formation</strong>: Rice touching the hot, lightly oiled surface loses moisture and browns into a crisp layer.</li>",
            ),
            (
                "<h2 class=\"wp-block-heading\">A Bowl of Memories, A Warmth Like No Other</h2>",
                "<h2 class=\"wp-block-heading\">What This Version Has and Has Not Verified</h2>",
            ),
            (
                "<li>Dolsot bibimbap is the perfect complete meal in a single dish.</li>",
                "<li>Dolsot bibimbap can be served as a one-bowl meal.</li>",
            ),
            (
                "<p class=\"wp-block-paragraph\">Dolsot bibimbap isn&#8217;t just dinner – it&#8217;s Korean food philosophy made tangible. In a single bowl, you experience the harmony of diverse ingredients, the balance of hot and cold, the contrast of tender and crispy. It&#8217;s mindful eating at its most delicious.</p>",
                "<p class=\"wp-block-paragraph\">This inherited recipe preserves its ingredient list and basic method. KFOOD Journal has not received an owner cooking log confirming the exact preheating time, yield, or result for a particular stone bowl, so use visual and audible cues and follow the cookware instructions.</p>",
            ),
            (
                "<p class=\"wp-block-paragraph\">Why not treat yourself this weekend? Whether you visit your local Korean restaurant or attempt making it at home, there&#8217;s something magical about that sizzling stone bowl, especially during these chilly days. The whole-body warmth that comes from this meal is an experience that goes beyond just satisfying hunger.</p>",
                "<p class=\"wp-block-paragraph\">For the first attempt, prepare the toppings before heating the bowl and keep the heat moderate. That leaves enough time to assemble the dish without scorching the rice.</p>",
            ),
        ],
        "append": """
<h2 class="wp-block-heading">Dolsot Bibimbap Troubleshooting</h2>
<ul class="wp-block-list">
<li><strong>No crisp rice layer:</strong> Preheat the bowl gradually, use warm rice, and wait until the rice at the edge starts to brown before mixing. Lower the heat if it browns too quickly.</li>
<li><strong>Rice burns before the toppings are warm:</strong> Lower the heat. A stone bowl stores heat, so medium or medium-low heat is usually enough once it is hot.</li>
<li><strong>The bottom turns soggy:</strong> Drain and squeeze blanched vegetables well before adding them.</li>
<li><strong>The egg stays too raw:</strong> Use a fully fried egg, or cover the bowl briefly so the residual heat cooks it further.</li>
</ul>

<h2 class="wp-block-heading" id="skillet-method">No Stone Bowl? Use Cast Iron</h2>
<p class="wp-block-paragraph">A small cast-iron skillet will not produce exactly the same table-side experience, but it can make a good crisp rice crust. Brush the hot skillet lightly with oil, press in warm rice, add the toppings, and cook over medium-low heat until the edges audibly sizzle. Protect the table with a heatproof trivet.</p>

<h2 class="wp-block-heading">Stone Bowl Safety</h2>
<p class="wp-block-paragraph">Check the manufacturer’s instructions before using a bowl on direct heat. Warm stone cookware gradually, keep it away from cold water while hot, and use dry oven mitts. The bowl remains hot long after serving. USDA guidance recommends cooking eggs until the yolk is firm; use pasteurized eggs or egg products when serving eggs raw or undercooked.</p>

<h2 class="wp-block-heading">Sources and Verification Limit</h2>
<p class="wp-block-paragraph">Egg handling follows the <a href="https://www.fsis.usda.gov/food-safety/safe-food-handling-and-preparation/eggs/shell-eggs-farm-table">USDA shell egg guidance</a>, and reheating guidance follows the <a href="https://www.fsis.usda.gov/food-safety/safe-food-handling-and-preparation/food-safety-basics/leftovers-and-food-safety">USDA leftovers guidance</a>. This inherited recipe is not labeled kitchen-tested because no owner cooking log was supplied for this review.</p>

<p class="wp-block-paragraph">New to Korean cooking? Start with our <a href="/korean-cooking-for-beginners/">five-dish Korean cooking plan</a>, or compare this recipe with <a href="/bibimbap/">classic bibimbap</a> and <a href="/bulgogi/">bulgogi</a>.</p>
""",
    },
    "yukgaejang": {
        "title": "Yukgaejang Recipe: Spicy Korean Beef Soup",
        "seo_title": "Yukgaejang Recipe: Spicy Korean Beef Soup | KFOOD Journal",
        "lastmod": "2026-08-04",
        "excerpt": (
            "Cook yukgaejang, a spicy Korean beef soup with shredded brisket, green onion, "
            "bean sprouts, and gochugaru, with substitutions and troubleshooting tips."
        ),
        "replacements": [
            (
                "<p class=\"wp-block-paragraph\">Hello everyone! This is Kfood Journal. Today, we&#8217;re introducing Yukgaejang, one of Korea&#8217;s most celebrated revitalizing soups. This fiery red broth filled with shredded beef and vegetables is the quintessential energy-boosting comfort food that Koreans turn to when they need strength and warmth.</p>",
                "<p class=\"wp-block-paragraph\">Yukgaejang is a spicy Korean beef soup made with shredded beef, green onion, vegetables, garlic, and red pepper. The useful decisions for a home cook are choosing a cut that shreds well, preparing the dried vegetables, and adding the red pepper without scorching it.</p>",
            ),
            (
                "<h2 class=\"wp-block-heading\">The History of Yukgaejang: From Royal Courts to Everyday Energy</h2>",
                "<h2 class=\"wp-block-heading\">What Defines Yukgaejang</h2>",
            ),
            (
                "<p class=\"wp-block-paragraph\">Yukgaejang evolved as a variation of Seolleongtang (ox bone soup) during the Joseon Dynasty, originally called &#8220;Yukgye&#8221; or &#8220;Yukgi.&#8221; It began as a nourishing dish enjoyed by the royal family and nobility but gradually became beloved by the general population. Traditional Yukgaejang was characterized by its rich beef broth simmered for hours, enhanced with spicy red pepper powder for an invigorating kick. Historically, various beef parts including offal (tripe, lungs, intestines) were used, but modern versions primarily use brisket or shank. Today, it&#8217;s a popular hangover remedy and a go-to dish when Koreans need physical and spiritual fortification.</p>",
                "<p class=\"wp-block-paragraph\">The <a href=\"https://www.hansik.or.kr/magazines/list/magazineDetail/31/2995?menuSn=429\">Korean Food Promotion Institute</a> describes yukgaejang as beef brisket and radish cooked until tender, then seasoned with green onion, taro stems, gosari, and gochugaru. Historical recipes use different beef cuts and seasonings, so this page presents one practical home version rather than a single definitive formula.</p>",
            ),
            (
                "<h2 class=\"wp-block-heading\">5 Golden Secrets for Perfect Yukgaejang</h2>",
                "<h2 class=\"wp-block-heading\">Five Technique Checks Before You Start</h2>",
            ),
            (
                "<li><strong>Simmer Beef Thoroughly</strong>: Cook the beef until it&#8217;s tender enough to easily shred, as this creates a deep, flavorful broth.</li>",
                "<li><strong>Check the Beef Before Shredding</strong>: Continue simmering until the beef separates with light pressure. A fixed time is less useful than the texture of the cut in your pot.</li>",
            ),
            (
                "<li><strong>Shred Beef Along the Grain</strong>: Shredding the beef along its grain creates the characteristic stringy texture that&#8217;s essential to authentic Yukgaejang.</li>",
                "<li><strong>Shred Beef Along the Grain</strong>: Pull the tender beef into long strands so it remains distinct among the vegetables.</li>",
            ),
            (
                "<li><strong>Incorporate Perilla Seed Powder</strong>: Adding a touch of perilla seed powder enhances the soup&#8217;s nuttiness and softens the spiciness.</li>",
                "<li><strong>Treat Perilla Seed Powder as Optional</strong>: Add a small amount for a nuttier, fuller broth, or leave it out when you want a cleaner beef flavor.</li>",
            ),
            (
                "<p class=\"wp-block-paragraph\">Yukgaejang is best enjoyed piping hot, served directly from the pot to the table. It&#8217;s traditionally eaten with a bowl of rice, and many Koreans mix their rice directly into the soup for a complete one-bowl meal known as &#8220;yukgaejang bap.&#8221; Crisp kimchi such as kkakdugi (cubed radish kimchi) or fresh cucumber kimchi provides a refreshing contrast to the soup&#8217;s spiciness. For those who enjoy extra heat, additional red chili powder or fresh chili peppers can be served on the side. This soup is particularly satisfying on cold winter days, rainy days, or after a night of drinking when hangover relief is needed.</p>",
                "<p class=\"wp-block-paragraph\">Serve yukgaejang with plain rice and a crisp side dish such as kkakdugi. Put extra gochugaru or sliced chili on the table instead of increasing the heat for the whole pot. For leftovers, divide the soup into shallow covered containers and refrigerate promptly.</p>",
            ),
            (
                "<h2 class=\"wp-block-heading\">A Bowl of Vitality, Yukgaejang&#8217;s Comfort</h2>",
                "<h2 class=\"wp-block-heading\">Serving and Storage</h2>",
            ),
            (
                "<p class=\"wp-block-paragraph\">A bowl of Yukgaejang is much more than just a meal—it&#8217;s a warm embrace offering strength when you&#8217;re feeling weak, a spicy revival for tired bodies, and a source of energy rooted in centuries of Korean culinary wisdom. The moment the fiery broth touches your lips and travels down your throat, a comforting warmth spreads throughout your body, instilling confidence to overcome any challenge. Why not share this revitalizing experience with loved ones after a long, tiring day or during the depths of winter?</p>",
                "<p class=\"wp-block-paragraph\">The USDA advises refrigerating cooked leftovers promptly in shallow containers, using most leftovers within 3 to 4 days, and reheating them to 165°F (74°C). Reheat only the portion you plan to serve so the vegetables are not repeatedly softened.</p>",
            ),
            (
                "<p class=\"wp-block-paragraph\">#KoreanFood #Yukgaejang #SpicySoup #BeefSoup #RevitalizingFood #HangoverCure #KfoodJournal</p>",
                "<h2 class=\"wp-block-heading\">Sources and Verification Limit</h2>",
            ),
            (
                "<p class=\"wp-block-paragraph\"><em>This article is part of the Korean Revitalizing Foods Series by Kfood Journal.</em></p>",
                "<p class=\"wp-block-paragraph\">The dish definition and historical comparison were checked against the <a href=\"https://www.hansik.or.kr/magazines/list/magazineDetail/31/2995?menuSn=429\">Korean Food Promotion Institute dish guide</a> and its <a href=\"https://www.hansik.or.kr/magazines/list/magazineDetail/32/3031\">historical cookbook feature</a>. Storage guidance follows the <a href=\"https://www.fsis.usda.gov/food-safety/safe-food-handling-and-preparation/food-safety-basics/steps-keep-food-safe\">USDA leftovers guidance</a>. This inherited recipe has not been labeled kitchen-tested because no owner cooking log was supplied for this review.</p>",
            ),
            (
                "src=\"/assets/post-images/2025/05/Yukgaejang-3.png\" alt=\"Yukgaejang 1\"",
                "src=\"/assets/post-images/2025/05/Yukgaejang-3.png\" alt=\"Hot soup served in a black stone bowl\"",
            ),
            (
                "src=\"/assets/post-images/2025/05/Yukgaejang-2.png\" alt=\"Yukgaejang 2\"",
                "src=\"/assets/post-images/2025/05/Yukgaejang-2.png\" alt=\"Red yukgaejang topped with sliced green onion\"",
            ),
            (
                "src=\"/assets/post-images/2025/05/Yukgaejang-1.png\" alt=\"Yukgaejang 1\"",
                "src=\"/assets/post-images/2025/05/Yukgaejang-1.png\" alt=\"Yukgaejang served with rice and kkakdugi\"",
            ),
        ],
        "append": """
<h2 class="wp-block-heading">Ingredient Substitutions That Keep the Soup Balanced</h2>
<ul class="wp-block-list">
<li><strong>No gosari:</strong> Use sliced shiitake or oyster mushrooms for a chewy, savory element. The result is not traditional, but it keeps the soup satisfying.</li>
<li><strong>No taro stems:</strong> Leave them out and add more green onion or mushrooms instead.</li>
<li><strong>No brisket:</strong> Beef shank or chuck works when simmered until it shreds easily.</li>
<li><strong>Less heat:</strong> Reduce the gochugaru, but keep the garlic, soy sauce, and green onion so the broth still has depth.</li>
</ul>

<h2 class="wp-block-heading">How to Keep Gochugaru from Turning Bitter</h2>
<p class="wp-block-paragraph">Gochugaru can scorch quickly in hot oil. Warm the oil over low heat, remove the pot from direct heat if necessary, and stir in the pepper flakes only until fragrant. Add broth before the flakes darken. If the soup tastes harsh, dilute it with unsalted broth and correct the seasoning at the end.</p>

<h2 class="wp-block-heading">Yukgaejang Troubleshooting</h2>
<ul class="wp-block-list">
<li><strong>Cloudy or greasy broth:</strong> Keep the beef at a gentle simmer and skim foam and excess fat as it cooks.</li>
<li><strong>Tough beef:</strong> Continue simmering before shredding; the meat should separate with light pressure.</li>
<li><strong>Flat flavor:</strong> Adjust soup soy sauce and salt separately. Soy sauce adds aroma and color, while salt raises seasoning without darkening the broth.</li>
<li><strong>Soft bean sprouts:</strong> Add them near the end and avoid prolonged reheating.</li>
</ul>

<p class="wp-block-paragraph">Build confidence with the <a href="/korean-cooking-for-beginners/">Korean cooking starter plan</a>, then try <a href="/seolleongtang/">seolleongtang</a> for a mild beef soup or <a href="/sundubu-jjigae/">sundubu jjigae</a> for another spicy broth.</p>
""",
    },
    "galbitang": {
        "title": "Galbitang Recipe: Clear Korean Short Rib Soup",
        "seo_title": "Korean Short Rib Soup Recipe (Galbitang) | KFOOD",
        "lastmod": "2026-12-28",
        "excerpt": (
            "Make galbitang with tender beef short ribs and a clear Korean broth, "
            "with blanching, low-simmer, seasoning, storage, and serving tips."
        ),
        "replacements": [
            (
                "<p class=\"wp-block-paragraph\"><strong>Hey there, soup lovers and rib enthusiasts!</strong> 🍖🍲 Are you tired of choosing between hearty meat dishes and light, nourishing soups? Ready to discover the Korean secret that combines fall-off-the-bone tender ribs with crystal-clear, soul-warming broth? Well, get ready to have your mind completely blown because I&#8217;m about to introduce you to <strong>Galbitang</strong> (갈비탕) &#8211; Korea&#8217;s legendary short rib soup that&#8217;s basically luxury comfort food in a bowl!</p>",
                '<p class="wp-block-paragraph">Galbitang is Korean beef short rib soup with a clear broth. This recipe walks through blanching the ribs and gently simmering them. Check the <a href="#ingredients">ingredients and optional additions</a> or jump to the <a href="#cooking-method">cooking steps</a>.</p>',
            ),
            (
                "<p class=\"wp-block-paragraph\">Imagine this: meaty short ribs so tender they practically melt off the bone, swimming in a pristine, golden broth that&#8217;s been simmered to perfection, with glass noodles dancing around like little flavor ninjas. Add some fresh scallions and a sprinkle of garlic, and you&#8217;ve got yourself a bowl that screams &#8220;I love you&#8221; in every language! This isn&#8217;t just soup &#8211; it&#8217;s edible poetry! 🎭✨</p>",
                "<p class=\"wp-block-paragraph\">For a clearer broth, rinse the blanched ribs well, begin again with fresh water, and keep the pot at a quiet simmer. Noodles, radish, green onion, and garlic are optional serving components rather than requirements.</p>",
            ),
            (
                "<h2 class=\"wp-block-heading\">Why Galbitang Will Ruin You for All Other Soups Forever</h2>",
                "<h2 class=\"wp-block-heading\">What to Look For in Galbitang</h2>",
            ),
            (
                "<p class=\"wp-block-paragraph\">Okay, real talk time! My first encounter with galbitang was at a fancy Korean BBQ place where I thought I was just ordering &#8220;some kind of rib soup&#8221; as a side dish. Boy, was I wrong! When that bowl arrived, looking like liquid gold with these gorgeous ribs peeking out, I thought, &#8220;Well, this looks fancy, but how good can soup really be?&#8221;</p>",
                "<p class=\"wp-block-paragraph\">The broth should taste beef-forward without being heavily seasoned. If it is cloudy, the first check is the blanching and rinsing step; if it tastes thin, reduce a portion of the strained broth before adding more salt.</p>",
            ),
            (
                "<p class=\"wp-block-paragraph\">That first spoonful changed everything. <strong>GAME. OVER.</strong> The broth was so clean yet so rich, like someone had captured the essence of comfort and turned it into liquid form. And when I tried the rib meat? It literally fell apart with my chopsticks &#8211; so tender, so flavorful, so perfectly balanced with that incredible broth. I sat there in stunned silence, realizing I&#8217;d been living my entire life without knowing this level of soup perfection existed!</p>",
                "<p class=\"wp-block-paragraph\">Use the meat as the final doneness check: a fork should enter with little resistance and the meat should separate from the bone without forcing it. Rib thickness, the cut, and the simmer all affect the time needed.</p>",
            ),
            (
                "<p class=\"wp-block-paragraph\">The genius of galbitang is how it manages to be both elegant and comforting at the same time. It&#8217;s fancy enough for special occasions but cozy enough to cure whatever&#8217;s bothering your soul. Plus, there&#8217;s something deeply satisfying about eating meat off the bone while sipping heavenly broth &#8211; it&#8217;s primal comfort food at its finest! 🦴💫</p>",
                "<p class=\"wp-block-paragraph\">Serve the ribs in the broth or remove the meat first for easier portioning. Each diner can add salt, pepper, garlic, and green onion at the table.</p>",
            ),
            (
                "<h2 class=\"wp-block-heading\">Everything You Need for This Liquid Luxury</h2>",
                '<h2 class="wp-block-heading" id="ingredients">Ingredients and Optional Additions</h2>',
            ),
            (
                "<h3 class=\"wp-block-heading\">The Rib Royalty (Stars of the Show)</h3>",
                "<h3 class=\"wp-block-heading\">For the Broth</h3>",
            ),
            (
                "<li>1 Asian pear, quartered (secret ingredient alert!)</li>",
                "<li>1 Asian pear, quartered</li>",
            ),
            (
                "<h3 class=\"wp-block-heading\">The Supporting Cast</h3>",
                "<h3 class=\"wp-block-heading\">For Serving</h3>",
            ),
            (
                "<li>2 oz sweet potato starch noodles (dangmyeon) &#8211; optional but amazing</li>",
                "<li>2 oz sweet potato starch noodles (dangmyeon), optional</li>",
            ),
            (
                "<h3 class=\"wp-block-heading\">Shopping Adventure Guide 🛒</h3>",
                "<h3 class=\"wp-block-heading\">Choosing the Ribs</h3>",
            ),
            (
                "<p class=\"wp-block-paragraph\"><strong>Korean grocery stores are your treasure map here!</strong> Look for pre-cut galbi in the meat section &#8211; they&#8217;re usually already cut in the perfect flanken style with the bone showing those beautiful cross-sections. <strong>H-Mart, 99 Ranch, or any Asian market</strong> will have these ready to go!</p>",
                "<p class=\"wp-block-paragraph\">Look for short ribs cut across the bones (flanken-style) if that is the presentation you want. Ask the butcher how the ribs were cut and choose pieces of similar thickness so they cook at a similar pace.</p>",
            ),
            (
                "<p class=\"wp-block-paragraph\"><strong>Can&#8217;t find Korean-style cuts?</strong> Ask your butcher to cut short ribs &#8220;flanken style&#8221; &#8211; they&#8217;ll know what you mean! <strong>No Asian pear?</strong> Regular pear or even a Granny Smith apple works as a substitute. The fruit adds natural sweetness and helps tenderize the meat!</p>",
                "<p class=\"wp-block-paragraph\">If Korean-style ribs are unavailable, ask whether the butcher can cut short ribs across the bones. A regular pear or apple can stand in for Asian pear, though the flavor will differ.</p>",
            ),
            (
                "<p class=\"wp-block-paragraph\"><strong>Sweet potato noodles missing?</strong> Skip them entirely or use thin rice noodles. The soup is incredible with or without them!</p>",
                "<p class=\"wp-block-paragraph\">Sweet potato noodles are optional. Omit them, or use a noodle that suits the serving size and cooking method.</p>",
            ),
            (
                "<h2 class=\"wp-block-heading\">Let&#8217;s Create Some Rib Soup Magic!</h2>",
                '<h2 class="wp-block-heading" id="cooking-method">Cooking Method</h2>',
            ),
            (
                "<h3 class=\"wp-block-heading\">Step 1: Rib Prep Ritual (The Foundation of Greatness)</h3>",
                "<h3 class=\"wp-block-heading\">Step 1: Soak, Blanch, and Rinse</h3>",
            ),
            (
                "<p class=\"wp-block-paragraph\">This step is crucial for that crystal-clear broth we&#8217;re after:</p>",
                "<p class=\"wp-block-paragraph\">Use this preparation sequence to remove surface impurities before starting the broth:</p>",
            ),
            (
                "<li>Bring to a vigorous boil and let it rage for 10-15 minutes</li>",
                "<li>Bring the ribs to a boil, then drain and rinse them before beginning the fresh broth</li>",
            ),
            (
                "<li><strong>Don&#8217;t panic about the foam and scum</strong> &#8211; this is totally normal!</li>",
                "<li>Discard the water and rinse away foam and residue</li>",
            ),
            (
                "<li>Drain everything and rinse the ribs under cold running water until squeaky clean</li>",
                "<li>Rinse the ribs under running water and clean the pot before refilling it</li>",
            ),
            (
                "<li><strong>This blanching step is your secret weapon</strong> for pristine broth!</li>",
                "<li>Start the broth with fresh water after rinsing</li>",
            ),
            (
                "<h3 class=\"wp-block-heading\">Step 2: The Great Simmer Symphony</h3>",
                "<h3 class=\"wp-block-heading\">Step 2: Simmer Until the Meat Is Tender</h3>",
            ),
            (
                "<p class=\"wp-block-paragraph\">Here&#8217;s where patience pays off big time:</p>",
                "<p class=\"wp-block-paragraph\">Keep the broth at a low simmer and check the rib texture as it cooks:</p>",
            ),
            (
                "<li><strong>The magic number:</strong> Simmer for 2-3 hours minimum, up to 4 hours for ultimate tenderness</li>",
                "<li>Continue simmering until a fork enters the meat easily; the required time varies with the ribs and heat</li>",
            ),
            (
                "<li><strong>Pro tip:</strong> The meat should be fork-tender and practically falling off the bone when ready!</li>",
                "<li>Check a thick piece before deciding the ribs are done</li>",
            ),
            (
                "<p class=\"wp-block-paragraph\"><strong>Pressure Cooker Shortcut:</strong> 45 minutes on high pressure, then natural release!</p>",
                "<p class=\"wp-block-paragraph\">Pressure-cooker timing depends on the appliance and rib thickness. Use the manufacturer’s instructions and check the meat before serving rather than relying on an inherited fixed time.</p>",
            ),
            (
                "<h3 class=\"wp-block-heading\">Step 3: The Broth Perfection Process</h3>",
                "<h3 class=\"wp-block-heading\">Step 3: Strain and Season</h3>",
            ),
            (
                "<li>Carefully remove all the ribs and set aside (don&#8217;t let them fall apart!)</li>",
                "<li>Remove the ribs carefully and set them aside</li>",
            ),
            (
                "<li>You should have a gorgeous, clear, golden broth &#8211; if it&#8217;s cloudy, strain again!</li>",
                "<li>Strain again if you prefer a clearer broth</li>",
            ),
            (
                "<li><strong>Taste test is crucial</strong> &#8211; the broth should be rich but not overpowering</li>",
                "<li>Season gradually with salt and pepper, then adjust to your preference</li>",
            ),
            (
                "<h3 class=\"wp-block-heading\">Step 4: Noodle and Garnish Prep</h3>",
                "<h3 class=\"wp-block-heading\">Step 4: Prepare Noodles and Garnish</h3>",
            ),
            (
                "<li>Prep your green onions and garlic</li>",
                "<li>Slice the green onions and prepare the garlic</li>",
            ),
            (
                "<li>Warm your serving bowls (this keeps everything hot longer!)</li>",
                "<li>Warm serving bowls if you want to help the soup stay hot at the table</li>",
            ),
            (
                "<h3 class=\"wp-block-heading\">Step 5: The Grand Assembly Masterpiece</h3>",
                "<h3 class=\"wp-block-heading\">Step 5: Assemble Each Bowl</h3>",
            ),
            (
                "<h2 class=\"wp-block-heading\">The Art of Galbitang Appreciation (It&#8217;s a Skill!)</h2>",
                "<h2 class=\"wp-block-heading\">Serving Choices</h2>",
            ),
            (
                "<p class=\"wp-block-paragraph\">Here&#8217;s how to maximize your galbitang experience:</p>",
                "<p class=\"wp-block-paragraph\">Choose a serving style that makes the ribs and broth easy to portion:</p>",
            ),
            (
                "<p class=\"wp-block-paragraph\"><strong>The Meat Liberation:</strong> Use your chopsticks to gently separate the meat from the bone. Don&#8217;t be shy &#8211; Korean dining is interactive!</p>",
                "<p class=\"wp-block-paragraph\"><strong>Ribs:</strong> Serve them on the bone, or separate the meat for easier eating.</p>",
            ),
            (
                "<p class=\"wp-block-paragraph\"><strong>Season Your Soul:</strong> Add minced garlic, salt, and pepper to taste. Everyone seasons their own bowl, so start conservative!</p>",
                "<p class=\"wp-block-paragraph\"><strong>Seasoning:</strong> Put minced garlic, salt, and pepper on the table so each diner can adjust the bowl.</p>",
            ),
            (
                "<p class=\"wp-block-paragraph\"><strong>The Noodle Dance:</strong> Twirl those sweet potato noodles around your chopsticks and slurp away. The texture contrast is divine!</p>",
                "<p class=\"wp-block-paragraph\"><strong>Noodles:</strong> Add them only after they are soft enough to separate easily.</p>",
            ),
            (
                "<p class=\"wp-block-paragraph\"><strong>Rice Integration:</strong> Some people add rice directly to the soup, others eat it alongside. Both ways are perfectly correct!</p>",
                "<p class=\"wp-block-paragraph\"><strong>Rice:</strong> Serve rice alongside, or add it to the soup if that is your preference.</p>",
            ),
            (
                "<p class=\"wp-block-paragraph\"><strong>Temperature Matters:</strong> This soup must be served blazing hot. We&#8217;re talking steam-rising, soul-warming hot!</p>",
                "<p class=\"wp-block-paragraph\"><strong>Temperature:</strong> Serve the soup hot, but take care with bowls and broth that retain heat.</p>",
            ),
            (
                "<h2 class=\"wp-block-heading\">Why Your Body Will Thank You Forever</h2>",
                "<h2 class=\"wp-block-heading\">Food-Safety Notes</h2>",
            ),
            (
                "<p class=\"wp-block-paragraph\">Galbitang isn&#8217;t just delicious &#8211; it&#8217;s basically health in a bowl:</p>",
                "<p class=\"wp-block-paragraph\">This page does not make nutrition or health claims. Handle the cooked soup as a perishable food:</p>",
            ),
            (
                "<li><strong>Protein powerhouse</strong> from high-quality beef short ribs</li>\n\n\n\n<li><strong>Collagen boost</strong> for healthy skin, joints, and bones</li>\n\n\n\n<li><strong>Iron rich</strong> &#8211; perfect for energy and immune support</li>\n\n\n\n<li><strong>Gentle on digestion</strong> despite being so satisfying</li>\n\n\n\n<li><strong>Hangover healing</strong> &#8211; Korean college students swear by this!</li>\n\n\n\n<li><strong>Comfort food therapy</strong> for stress, sadness, or just life in general</li>",
                "<li>Refrigerate leftovers within 2 hours of cooking; use 1 hour when the surrounding temperature is above 90°F (32°C).</li>\n\n\n\n<li>Divide soup into shallow containers so it cools more quickly.</li>\n\n\n\n<li>Keep refrigerated leftovers at 40°F (4°C) or below and use them within 3 to 4 days.</li>\n\n\n\n<li>Freeze portions you will not use within that period.</li>",
            ),
            (
                "<h2 class=\"wp-block-heading\">Creative Twists That&#8217;ll Elevate Your Game</h2>",
                "<h2 class=\"wp-block-heading\">Optional Variations</h2>",
            ),
            (
                "<p class=\"wp-block-paragraph\"><strong>Ready to customize your galbitang?</strong> Try these variations:</p>",
                "<p class=\"wp-block-paragraph\">These changes alter the result, so treat them as options rather than a single traditional formula:</p>",
            ),
            (
                "<li><strong>Luxury Version:</strong> Use prime grade short ribs for ultimate richness</li>\n\n\n\n<li><strong>Veggie Power:</strong> Add daikon radish, napa cabbage, or mushrooms during the last 30 minutes</li>\n\n\n\n<li><strong>Spicy Kick:</strong> Serve with a side of kimchi or add a touch of gochugaru</li>\n\n\n\n<li><strong>Herbal Healing:</strong> Add a few pieces of Korean ginseng for extra wellness benefits</li>\n\n\n\n<li><strong>Modern Fusion:</strong> Garnish with microgreens or serve with artisanal kimchi</li>",
                "<li><strong>Radish or mushrooms:</strong> Add them near the end so they do not overcook.</li>\n\n\n\n<li><strong>Spicy side:</strong> Serve kimchi or gochugaru separately rather than changing the whole pot.</li>\n\n\n\n<li><strong>Ginseng:</strong> Use it only if its flavor suits the broth; it is a flavor choice, not a health claim.</li>\n\n\n\n<li><strong>Garnish:</strong> Green onion and radish keep the presentation simple.</li>",
            ),
            (
                "<h2 class=\"wp-block-heading\">The Cultural Comfort Connection</h2>\n\n\n\n<p class=\"wp-block-paragraph\">Galbitang holds a special place in Korean culture as the ultimate special occasion soup. Traditionally served during celebrations, family gatherings, and important milestones, it represents abundance, care, and the best of Korean hospitality.</p>\n\n\n\n<p class=\"wp-block-paragraph\">The dish originated from Korean royal court cuisine, where it was considered a delicacy worthy of kings. What makes it beautiful is how it trickled down to become comfort food for everyone &#8211; proof that the best luxuries are the ones that nourish both body and spirit.</p>\n\n\n\n<p class=\"wp-block-paragraph\">In Korean families, making galbitang is often a labor of love passed down through generations. Mothers teach daughters the perfect balance of seasonings, the importance of patience during simmering, and the art of achieving that crystal-clear broth that defines mastery.</p>",
                "<h2 class=\"wp-block-heading\">What This Version Does and Does Not Claim</h2>\n\n\n\n<p class=\"wp-block-paragraph\">Galbitang recipes vary by household, restaurant, rib cut, and seasoning preference. This page keeps one inherited home-style version and does not claim a single royal-court origin or definitive traditional formula.</p>\n\n\n\n<p class=\"wp-block-paragraph\">No author cooking log was supplied for this review. The recipe is therefore not labeled kitchen-tested, and exact timing, yield, and taste should be adjusted after checking the ribs and broth in your own kitchen.</p>",
            ),
            (
                "<h2 class=\"wp-block-heading\">Your Galbitang Mastery Challenge!</h2>\n\n\n\n<p class=\"wp-block-paragraph\"><strong>Are you ready to join the ranks of galbitang masters?</strong> I challenge you to make this soup from scratch and document your journey from raw ribs to liquid gold! Capture that beautiful blanching process, set up time-lapse videos of your simmering, and most importantly &#8211; record your first taste reaction!</p>\n\n\n\n<p class=\"wp-block-paragraph\"><strong>Level up challenge:</strong> Make it a special dinner party centerpiece! Serve galbitang as the main event with banchan (Korean side dishes), steamed rice, and maybe some Korean pears for dessert. Your guests will think you&#8217;ve transported them directly to Seoul!</p>\n\n\n\n<p class=\"wp-block-paragraph\">Here&#8217;s the beautiful truth about mastering galbitang &#8211; once you nail this recipe, you&#8217;ll have a secret weapon for every occasion. Sick friend? Galbitang. Cold winter day? Galbitang. Want to impress someone special? Galbitang. It&#8217;s the Swiss Army knife of comfort food!</p>\n\n\n\n<p class=\"wp-block-paragraph\"><strong>Have you tried authentic galbitang before? What&#8217;s your favorite Korean soup that makes you feel like you&#8217;re getting a warm hug? Share your Korean comfort food stories in the comments &#8211; let&#8217;s build a community of soup soul-mates!</strong></p>\n\n\n\n<p class=\"wp-block-paragraph\"><em>P.S. &#8211; If you take on this galbitang challenge, please tag me in your progress photos! I&#8217;m absolutely dying to see those beautiful clear broths and tender ribs. Your future comfort-food-craving self will worship you for learning this recipe!</em> 🍖🍲💙</p>",
                "<h2 class=\"wp-block-heading\">Sources and Verification Limit</h2>\n\n\n\n<p class=\"wp-block-paragraph\">Storage guidance follows the <a href=\"https://ask.fsis.usda.gov/article/How-do-I-handle-leftovers-safely\">USDA leftovers guidance</a>: refrigerate cooked food promptly, use shallow containers for cooling, and use refrigerated leftovers within 3 to 4 days. This inherited recipe has not been labeled kitchen-tested because no owner cooking record was supplied for this review.</p>",
            ),
            (
                "src=\"/assets/post-images/2025/06/galbitang-1.png\" alt=\"Galbitang 1\"",
                "src=\"/assets/post-images/2025/06/galbitang-1.png\" alt=\"Galbitang short-rib soup in a bowl\"",
            ),
            (
                "src=\"/assets/post-images/2025/06/galbitang-4.png\" alt=\"Galbitang 2\"",
                "src=\"/assets/post-images/2025/06/galbitang-4.png\" alt=\"Galbitang broth with short ribs and garnish\"",
            ),
            (
                "src=\"/assets/post-images/2025/06/galbitang-2.png\" alt=\"Galbitang 3\"",
                "src=\"/assets/post-images/2025/06/galbitang-2.png\" alt=\"Bowl of galbitang served with beef ribs\"",
            ),
        ],
        "append": """
<h2 class="wp-block-heading">Galbitang Troubleshooting</h2>
<ul class="wp-block-list">
<li><strong>Cloudy broth:</strong> Blanch and rinse the ribs first, then keep the fresh broth at a gentle simmer instead of a rolling boil.</li>
<li><strong>Greasy soup:</strong> Skim during cooking, or chill the strained broth and lift off the hardened fat before reheating.</li>
<li><strong>Tough short ribs:</strong> Continue simmering until a fork enters the meat easily. Cooking time depends on rib thickness.</li>
<li><strong>Weak flavor:</strong> Reduce the strained broth slightly before adding more salt. Seasoning a watery broth more heavily will not create the same depth.</li>
</ul>

<h2 class="wp-block-heading">Serving, Storage, and Reheating</h2>
<p class="wp-block-paragraph">Serve galbitang with plain rice, sliced green onion, and a crisp kimchi such as kkakdugi. Cool leftovers promptly and refrigerate the ribs in the broth so the meat stays moist. Reheat only the portion you plan to eat and bring the broth to a full simmer before serving.</p>

<p class="wp-block-paragraph">Compare this clear short-rib broth with mild <a href="/seolleongtang/">seolleongtang</a> and spicy <a href="/yukgaejang/">yukgaejang</a>. If this is your first week cooking Korean food, begin with the <a href="/korean-cooking-for-beginners/">five-dish Korean cooking starter plan</a>.</p>
""",
    },
    "haemultang": {
        "title": "Haemultang Recipe: Spicy Korean Seafood Stew",
        "seo_title": "Haemultang Recipe: Korean Seafood Stew | KFOOD Journal",
        "lastmod": "2026-09-01",
        "excerpt": (
            "Make haemultang with crab, shrimp, squid, clams, mussels, and fish, "
            "using a practical cooking order and clear seafood-safety checks."
        ),
        "content": """
<p class="wp-block-paragraph">Haemultang is a spicy Korean stew made with a mixture of seafood, vegetables, gochugaru, and gochujang. This inherited version uses crab, shrimp, squid, clams, mussels, and white fish. The main challenge is not the seasoning; it is preparing the seafood safely and adding each item in an order that avoids overcooking the quick-cooking pieces.</p>

<p class="wp-block-paragraph"><strong>Bottom line:</strong> Prepare every ingredient before heating the pot. Start with crab and firm fish, add shellfish and shrimp after the broth returns to a simmer, and add squid near the end. Use temperature and visual doneness checks rather than one fixed time because seafood size, starting temperature, and pot load vary.</p>

<figure class="wp-block-image size-full is-resized"><img loading="lazy" decoding="async" width="512" height="341" src="/assets/post-images/2025/06/Haemultang-2.png" alt="Spicy Korean haemultang seafood stew" class="wp-image-302" style="width:730px;height:auto" /></figure>

<h2 class="wp-block-heading">Haemultang Ingredients</h2>

<h3 class="wp-block-heading">Seafood</h3>
<ul class="wp-block-list">
<li>2 whole blue crabs, cleaned and quartered</li>
<li>1 lb large shrimp, shells on</li>
<li>1 lb squid, cleaned and cut into rings</li>
<li>1 lb littleneck clams, scrubbed clean</li>
<li>1/2 lb mussels, scrubbed and debearded</li>
<li>8 oz firm white fish, such as cod or halibut, cut into chunks</li>
</ul>

<h3 class="wp-block-heading">Broth and Seasoning</h3>
<ul class="wp-block-list">
<li>8 cups seafood or chicken stock</li>
<li>3 tablespoons gochugaru (Korean red pepper flakes)</li>
<li>2 tablespoons gochujang (Korean chile paste)</li>
<li>2 tablespoons soy sauce</li>
<li>1 tablespoon fish sauce</li>
<li>2 tablespoons rice wine or mirin</li>
<li>1 tablespoon sesame oil</li>
</ul>

<h3 class="wp-block-heading">Vegetables and Aromatics</h3>
<ul class="wp-block-list">
<li>1 onion, sliced</li>
<li>6 cloves garlic, minced</li>
<li>2-inch piece ginger, julienned</li>
<li>4 green onions, cut into 2-inch pieces</li>
<li>1 Korean radish, julienned, or regular radish</li>
<li>1 bunch Korean crown daisy, or spinach</li>
<li>2 jalapeño peppers, sliced, optional</li>
</ul>

<h2 class="wp-block-heading">Haemultang Cooking Method</h2>
<ol class="wp-block-list">
<li id="recipe-step-1"><strong>Prepare the seafood safely.</strong> Keep raw seafood and its tools separate from ready-to-eat foods. Scrub the clams and mussels and discard any with cracked shells. Live clams and mussels that remain open after tapping should also be discarded. Clean and portion the crab, shrimp, squid, and fish.</li>
<li id="recipe-step-2"><strong>Build the seasoning base.</strong> Heat the sesame oil over moderate heat. Add the onion, garlic, and ginger and stir until aromatic. Stir in the gochugaru and gochujang briefly, then add the soy sauce, fish sauce, and rice wine before the chile mixture scorches.</li>
<li id="recipe-step-3"><strong>Start the broth.</strong> Add the stock and radish and bring the pot to a boil, then reduce it to a steady simmer. Taste only after the seafood has cooked because the shellfish and fish sauce will change the salt level.</li>
<li id="recipe-step-4"><strong>Add the sturdy seafood first.</strong> Add the crab and firm fish pieces. When the broth returns to a simmer, add the clams and mussels, followed by the shrimp. Avoid crowding the pot so the broth can return to temperature.</li>
<li id="recipe-step-5"><strong>Finish with quick-cooking ingredients.</strong> Add the squid near the end, then add the green onion, crown daisy or spinach, and optional jalapeño. Keep the stew at a simmer just until the seafood is cooked through.</li>
<li id="recipe-step-6"><strong>Check doneness before serving.</strong> Most seafood should reach 145°F (63°C). Fish should be opaque and flake easily, and shrimp and crab flesh should be pearly or white and opaque. Discard clams or mussels that did not open during cooking. Adjust the final seasoning and serve with rice.</li>
</ol>

<figure class="wp-block-image size-full is-resized"><img loading="lazy" decoding="async" width="512" height="341" src="/assets/post-images/2025/06/Haemultang-3.png" alt="Crab and shellfish in haemultang broth" class="wp-image-303" style="width:730px;height:auto" /></figure>

<h2 class="wp-block-heading">Ingredient Choices and Tradeoffs</h2>
<ul class="wp-block-list">
<li><strong>Crab:</strong> Blue crab is listed in the inherited recipe, but another edible crab can be used. Larger pieces take longer to heat through.</li>
<li><strong>Shell-on shrimp:</strong> The shells add flavor to the broth, while peeled shrimp make serving easier.</li>
<li><strong>Squid:</strong> Add it late because prolonged cooking can make the texture firm and chewy.</li>
<li><strong>Crown daisy:</strong> This herb has a distinctive flavor. Spinach is milder but wilts in a similar way.</li>
<li><strong>Heat level:</strong> Reduce either the gochugaru or jalapeño first. Changing one ingredient at a time makes the result easier to judge.</li>
</ul>

<h2 class="wp-block-heading">Common Problems</h2>
<ul class="wp-block-list">
<li><strong>The broth is too salty:</strong> Wait until the shellfish opens before adding more soy sauce or fish sauce. Dilute with unsalted stock if necessary.</li>
<li><strong>The chile base tastes bitter:</strong> The gochugaru or gochujang may have scorched. Keep the heat moderate and add liquid promptly.</li>
<li><strong>The seafood cooks unevenly:</strong> Cut thick fish into similar pieces and allow the broth to return to a simmer between additions.</li>
<li><strong>The squid is chewy:</strong> Add it after the other seafood is nearly cooked and remove the pot from heat once the doneness checks are met.</li>
</ul>

<h2 class="wp-block-heading">Food Safety and Verification Limit</h2>
<p class="wp-block-paragraph">The <a href="https://www.fda.gov/food/buy-store-serve-safe-food/selecting-and-serving-fresh-and-frozen-seafood-safely">FDA seafood guidance</a> provides the 145°F (63°C) target, visual doneness cues, and shellfish discard rules used above. The <a href="https://www.fda.gov/food/buy-store-serve-safe-food/safe-food-handling">FDA safe food handling guidance</a> recommends separating raw seafood from ready-to-eat food and using safe thawing methods.</p>

<p class="wp-block-paragraph">This page preserves an archived ingredient list and broad cooking order. No owner cooking log was supplied to confirm the exact yield, burner setting, or cooking time for this mixture, so it is not labeled kitchen-tested. Check the seafood in the actual pot and follow local food-safety guidance.</p>

<figure class="wp-block-image size-full"><img loading="lazy" decoding="async" width="800" height="752" src="/assets/post-images/2025/06/Haemultang-4.png" alt="Finished haemultang served in its cooking pot" class="wp-image-304" /></figure>

<h2 class="wp-block-heading">What to Cook Next</h2>
<p class="wp-block-paragraph">For another seafood stew, compare the order of ingredients in <a href="/sundubu-jjigae/">sundubu jjigae</a>. For a fermented soybean broth, see <a href="/doenjang-jjigae/">doenjang jjigae</a>. The <a href="/korean-cooking-for-beginners/">Korean cooking starter plan</a> explains how to organize a small pantry and a first week of Korean meals.</p>
""",
    },
    "godeungeo-gui": {
        "title": "Godeungeo Gui Recipe: Korean Grilled Mackerel with Crispy Skin",
        "seo_title": "Korean Grilled Mackerel (Godeungeo Gui) | KFOOD",
        "lastmod": "2026-12-24",
        "excerpt": (
            "Make Korean grilled mackerel with a dry, crisp skin using a grill or skillet, "
            "with clear doneness checks, serving options, and bone-safety notes."
        ),
        "content": """
<p class="wp-block-paragraph">Godeungeo gui is Korean grilled mackerel seasoned with salt. You can make it on an outdoor grill or in a heavy skillet. See the <a href="#ingredients">ingredient list</a>, jump to the <a href="#cooking-method">cooking steps</a>, or <a href="#grill-or-skillet">compare the grill and skillet methods</a>.</p>

<p class="wp-block-paragraph"><strong>Bottom line:</strong> Keep the fish cold until preparation, dry it thoroughly, season it lightly, and cook it skin-side down first. A food thermometer in the thickest part should reach 145°F (63°C); without one, check that the flesh is opaque and separates easily with a fork.</p>

<figure class="wp-block-image size-full is-resized"><img loading="lazy" decoding="async" width="512" height="341" src="/assets/post-images/2025/06/Godeungeo-gui-5.png" alt="Korean grilled mackerel with browned skin" class="wp-image-297" style="width:730px;height:auto" /></figure>

<h2 class="wp-block-heading" id="ingredients">Godeungeo Gui Ingredients</h2>

<h3 class="wp-block-heading">Fish and Seasoning</h3>
<ul class="wp-block-list">
<li>2 to 3 whole fresh mackerel, about 1 lb each, cleaned and gutted</li>
<li>Coarse sea salt or kosher salt</li>
<li>Black pepper</li>
<li>A small amount of sesame oil, optional</li>
<li>Lemon or lime wedges</li>
</ul>

<h3 class="wp-block-heading">Optional Serving Items</h3>
<ul class="wp-block-list">
<li>Korean lettuce leaves for wrapping</li>
<li>Steamed short-grain rice</li>
<li>Ssamjang, or gochujang mixed with a small amount of sesame oil</li>
<li>Kimchi</li>
<li>Korean bean sprout salad</li>
<li>Pickled radish</li>
<li>Seasoned spinach or another vegetable side</li>
</ul>

<h2 class="wp-block-heading" id="cooking-method">Godeungeo Gui Cooking Method</h2>
<ol class="wp-block-list">
<li id="recipe-step-1"><strong>Prepare the fish.</strong> Keep the mackerel refrigerated until needed. Remove any remaining innards or membrane, rinse only if necessary, and pat the surface and cavity very dry. Check the flesh for visible bones.</li>
<li id="recipe-step-2"><strong>Season lightly.</strong> Sprinkle salt over the skin, flesh, and cavity, with optional black pepper. Let the salt sit briefly while the cooking surface heats, then blot away moisture that appears on the skin.</li>
<li id="recipe-step-3"><strong>Heat the cooking surface.</strong> Preheat clean grill grates or a heavy skillet over moderate heat. Oil the surface lightly; brush the fish with a small amount of sesame oil only if desired.</li>
<li id="recipe-step-4"><strong>Cook skin-side down first.</strong> Place the mackerel on the hot surface and leave it undisturbed until the skin is browned and releases with gentle pressure. If it sticks firmly, wait and check again instead of forcing it.</li>
<li id="recipe-step-5"><strong>Turn and finish.</strong> Turn the fish carefully and cook the flesh side. Whole fish and thick pieces need more time than thin fillets, so judge the actual fish rather than one fixed time.</li>
<li id="recipe-step-6"><strong>Check doneness.</strong> Insert a food thermometer into the thickest flesh without touching bone and confirm 145°F (63°C). The flesh should also be opaque and separate easily with a fork. Transfer to a clean plate.</li>
<li id="recipe-step-7"><strong>Serve and check for bones.</strong> Serve with citrus, rice, and optional banchan. Mackerel can contain fine bones, so inspect each portion carefully, especially when serving children or older diners.</li>
</ol>

<figure class="wp-block-image size-full is-resized"><img loading="lazy" decoding="async" width="512" height="341" src="/assets/post-images/2025/06/Godeungeo-gui-3.png" alt="Mackerel cooking skin-side down" class="wp-image-298" style="width:730px;height:auto" /></figure>

<h2 class="wp-block-heading" id="grill-or-skillet">Grill or Skillet?</h2>
<ul class="wp-block-list">
<li><strong>Outdoor grill:</strong> Smoke and dripping fat stay outside, but delicate skin can stick to poorly cleaned grates. Oil the grates and turn only when the fish releases.</li>
<li><strong>Heavy skillet:</strong> The flat surface makes contact easier to control and works well for fillets. Ventilate the kitchen and avoid crowding the pan.</li>
<li><strong>Whole fish:</strong> It retains moisture well but takes longer to cook and requires more bone checking at the table.</li>
<li><strong>Skin-on fillet:</strong> It cooks faster and portions easily, but it can dry out sooner after turning.</li>
</ul>

<h2 class="wp-block-heading">Crispy-Skin Troubleshooting</h2>
<ul class="wp-block-list">
<li><strong>The fish sticks:</strong> The surface may be insufficiently heated or oiled, or the fish may have been moved before the skin released.</li>
<li><strong>The skin stays pale:</strong> Blot the fish more thoroughly and leave space around each piece so moisture can escape.</li>
<li><strong>The outside darkens too quickly:</strong> Reduce the heat and continue cooking until the center reaches the doneness check.</li>
<li><strong>The flesh is dry:</strong> Begin checking the thickest part early and remove the fish once it reaches 145°F (63°C).</li>
</ul>

<h2 class="wp-block-heading">Buying, Storage, and Verification Limit</h2>
<p class="wp-block-paragraph">The <a href="https://www.fda.gov/food/buy-store-serve-safe-food/selecting-and-serving-fresh-and-frozen-seafood-safely">FDA seafood guidance</a> recommends choosing fish that is refrigerated or displayed on fresh ice and avoiding fish with sour, rancid, or ammonia-like odor. It also provides the 145°F (63°C) target and the opaque, easily flaked visual cue. The same temperature appears in the <a href="https://www.foodsafety.gov/food-safety-charts/safe-minimum-internal-temperatures">FoodSafety.gov minimum-temperature chart</a>.</p>

<p class="wp-block-paragraph">This page preserves an archived ingredient list and broad grilling method. No owner cooking log was supplied to confirm a particular fish size, salt amount, heat setting, or cooking time, so the recipe is not labeled kitchen-tested. Check the fish in front of you and follow local food-safety guidance.</p>

<figure class="wp-block-image size-full"><img loading="lazy" decoding="async" width="1024" height="1024" src="/assets/post-images/2025/06/Godeungeo-gui-1-1024x1024.webp" alt="Finished godeungeo gui served with Korean side dishes" class="wp-image-299" /></figure>

<h2 class="wp-block-heading">Build a Simple Korean Meal</h2>
<p class="wp-block-paragraph">Serve the fish with rice, kimchi, and one vegetable side rather than preparing every optional accompaniment. The <a href="/korean-cooking-for-beginners/">Korean cooking starter plan</a> explains the meal order, and <a href="/doenjang-jjigae/">doenjang jjigae</a> is a useful soup to compare when planning the rest of the table.</p>
""",
    },
    "kongnamul-gukbap": {
        "title": "Kongnamul-Gukbap Recipe: Soybean Sprout Soup with Rice",
        "lastmod": "2026-09-27",
        "excerpt": "Make kongnamul-gukbap with soybean sprouts, broth, and cooked rice, with guidance on seasoning, cooking the sprouts, and adding an optional cooked egg.",
        "content": """
<p class="wp-block-paragraph">Make kongnamul-gukbap with soybean sprouts, broth, and cooked rice, with guidance on seasoning, cooking the sprouts, and adding an optional cooked egg.</p>
<p class="wp-block-paragraph">The main choices are the sprouts, the saltiness of the stock, and when to add the rice. Use soybean sprouts labeled kongnamul, cook them thoroughly in the broth, then add freshly cooked rice near the end. Taste before adding more salt: stock, soy sauce, and optional fish sauce all contribute seasoning.</p>
<figure class="wp-block-image size-full is-resized"><img loading="lazy" decoding="async" width="600" height="600" src="/assets/post-images/2025/06/Kongnamul-gukbap-3.png" alt="Kongnamul-gukbap with soybean sprouts and rice" class="wp-image-308" style="width:730px;height:auto" /></figure>
<h2 class="wp-block-heading">Choose Soybean Sprouts</h2>
<p class="wp-block-paragraph">Kongnamul means soybean sprouts. Check the package rather than buying an unspecified bag of bean sprouts: mung bean sprouts are a different ingredient. <a href="https://www.maangchi.com/recipe/kongnamul-gukbap">Maangchi's kongnamul-gukbap recipe</a> is a reference for this distinction; the beef or chicken stock version below retains this site's archived ingredient list and is not a reproduction of that recipe.</p>
<h2 class="wp-block-heading">Kongnamul-Gukbap Ingredients</h2>
<ul class="wp-block-list">
<li>2 cups soybean sprouts (kongnamul), rinsed and drained</li>
<li>6–8 cups clear beef or chicken stock</li>
<li>1 cup freshly cooked short-grain rice, plus extra to serve if desired</li>
<li>2 green onions, chopped</li>
<li>3 cloves garlic, minced</li>
<li>1 tablespoon sesame oil</li>
<li>1 teaspoon soy sauce</li>
<li>1/2 teaspoon grated ginger</li>
<li>Up to 1 tablespoon fish sauce, optional; add gradually to taste</li>
<li>Salt and white pepper, to taste</li>
<li>A pinch of gochugaru (Korean chili flakes), optional</li>
<li>1 egg per serving, optional; cook separately until white and yolk are firm</li>
<li>Kimchi, optional, to serve alongside</li>
</ul>
<h2 class="wp-block-heading">Kongnamul-Gukbap Cooking Method</h2>
<ol class="wp-block-list">
<li id="recipe-step-1"><strong>Prepare the ingredients.</strong> Rinse the soybean sprouts under running water, remove damaged pieces, and drain. Chop the green onions and prepare the garlic and ginger.</li>
<li id="recipe-step-2"><strong>Start the broth.</strong> Warm the sesame oil in a large pot over medium heat. Add garlic and ginger, stir until fragrant without browning, then carefully add 6 cups of stock and bring to a boil.</li>
<li id="recipe-step-3"><strong>Cook the sprouts.</strong> Add the soybean sprouts and return the broth to a boil, then simmer until the sprouts are thoroughly cooked. Do not stop at a brief blanch simply to retain crunch.</li>
<li id="recipe-step-4"><strong>Season gradually.</strong> Add the soy sauce. If using fish sauce, add a little at a time and taste before adding more. Add white pepper and salt only as needed.</li>
<li id="recipe-step-5"><strong>Add rice and green onions.</strong> Stir in the freshly cooked rice and chopped green onions, and simmer until hot throughout. Add some of the remaining stock if you prefer more broth, then taste again.</li>
<li id="recipe-step-6"><strong>Finish and serve.</strong> Ladle into bowls. Add optional gochugaru and, if wanted, an egg cooked separately until both white and yolk are firm. Serve with optional kimchi and extra rice.</li>
</ol>
<figure class="wp-block-image size-full is-resized"><img loading="lazy" decoding="async" width="540" height="360" src="/assets/post-images/2025/06/Kongnamul-gukbap-5.png" alt="A bowl of kongnamul-gukbap" class="wp-image-310" style="width:730px;height:auto" /></figure>
<h2 class="wp-block-heading">Adjust the Bowl to Your Taste</h2>
<ul class="wp-block-list">
<li><strong>Too salty:</strong> Add a little water, bring the soup back to a simmer, and taste again before adding any more seasoning.</li>
<li><strong>Prefer firmer rice:</strong> Keep the cooked rice separate until serving and ladle the finished soup over it. Simmering rice in the pot gives a softer result.</li>
<li><strong>Want less heat:</strong> Omit the gochugaru and offer it separately.</li>
<li><strong>Prefer vegetable stock:</strong> Replace the beef or chicken stock and omit fish sauce. Check any kimchi served alongside for fish or seafood ingredients if you need a vegetarian meal.</li>
</ul>
<h2 class="wp-block-heading">Cooking Guidance and Recipe Limits</h2>
<p class="wp-block-paragraph">The <a href="https://www.fda.gov/food/people-risk-foodborne-illness/fruits-veggies-and-juices-food-safety-moms-be">FDA's sprout guidance</a> recommends thorough cooking; rinsing alone does not remove all potential contamination. Its <a href="https://www.fda.gov/food/buy-store-serve-safe-food/what-you-need-know-about-egg-safety">egg guidance</a> recommends cooking until both the white and yolk are firm. This recipe uses a separately cooked egg rather than relying on hot soup in a serving bowl to cook a raw one.</p>
<p class="wp-block-paragraph">The quantities and stock choices come from this site's archived recipe. No owner cooking log was supplied to confirm yield, cooking time, or the finished balance, so this version is not labeled kitchen-tested. Begin with the smaller stock quantity and adjust the broth and rice to your preference.</p>
<h2 class="wp-block-heading">Plan Your Next Korean Soup</h2>
<p class="wp-block-paragraph">Start with the <a href="/korean-cooking-for-beginners/">Korean cooking guide for beginners</a> for pantry planning. Compare this broth with <a href="/miyeokguk/">miyeokguk, Korean seaweed soup</a>, or try <a href="/doenjang-jjigae/">doenjang jjigae, a soybean paste stew</a>, for a different soup base.</p>
""",
    },
}

BEGINNER_GUIDE_PATH = "/korean-cooking-for-beginners/"
BEGINNER_GUIDE_KO_PATH = "/ko/korean-cooking-for-beginners/"
BEGINNER_GUIDE_IMAGE = "/assets/images/korean-cooking-beginners-hero.webp"

# Historical duplicate URLs remain available, while their search signals are
# consolidated to the newer canonical copy.
CANONICAL_ALIASES = {
    "naengmyeon-kr": "naengmyeon-2",
    "galbijjim-kr": "galbijjim-kr-2",
}

# Pair translations only where the relationship was confirmed in the archive.
KO_TO_EN = {
    "%ea%b0%90%ec%9e%90%ed%83%95-gamjatang": "gamjatang",
    "miyeokguk-kr": "miyeokguk",
    "galbitang-2": "galbitang",
    "seolleongtang-2": "seolleongtang",
    "bibim-naengmyeon-2": "bibim-naengmyeon",
    "kongguksu-2": "kongguksu",
    "kimchi-fried-rice-2": "kimchi-fried-rice",
    "kalguksu-kr": "kalguksu",
    "yukgaejang-kr": "yukgaejang",
    "sundubu-jjigae-kr": "sundubu-jjigae",
    "budae-jjigae-kr": "budae-jjigae",
    "galbijjim-kr-2": "galbijjim",
    "galbijjim-kr": "galbijjim",
    "naengmyeon-2": "naengmyeon",
    "naengmyeon-kr": "naengmyeon",
    "pajeon-kr": "pajeon",
    "samgyetang-kr": "samgyetang",
    "doenjang-jjigae-kr": "doenjang-jjigae",
    "tteokbokki-kr": "tteokbokki",
    "kimchi-jjigae-2": "kimchi-jjigae",
    "dolsot-bibimbap-kr": "dolsot-bibimbap",
    "japchae-kr": "japchae",
    "bibimbap-2": "bibimbap",
    "bulgogi-2": "bulgogi",
    "gimbap": "gimbab",
}
EN_TO_KO = {}
for ko_slug, en_slug in KO_TO_EN.items():
    if ko_slug not in CANONICAL_ALIASES:
        EN_TO_KO[en_slug] = ko_slug


class ContentSanitizer(HTMLParser):
    """Remove migrated scripts, ad blocks, styles, forms and related cards."""

    blocked_tags = {"script", "style", "form"}
    blocked_classes = {"adsbygoogle", "wp-block-kadence-posts", "kb-posts"}
    void_tags = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.output: list[str] = []
        self.blocked_depth = 0

    def should_block(self, tag: str, attrs: list[tuple[str, str | None]]) -> bool:
        if tag in self.blocked_tags:
            return True
        classes = next((value or "" for key, value in attrs if key == "class"), "").split()
        return (tag == "ins" and "adsbygoogle" in classes) or bool(self.blocked_classes.intersection(classes))

    def handle_starttag(self, tag, attrs):
        if self.blocked_depth:
            self.blocked_depth += 1
            return
        if self.should_block(tag, attrs):
            self.blocked_depth = 1
            return
        rendered = []
        for key, value in attrs:
            if key.startswith("on"):
                continue
            rendered.append(key if value is None else f'{key}="{html.escape(value, quote=True)}"')
        suffix = (" " + " ".join(rendered)) if rendered else ""
        self.output.append(f"<{tag}{suffix}>")

    def handle_startendtag(self, tag, attrs):
        if self.blocked_depth or self.should_block(tag, attrs):
            return
        rendered = []
        for key, value in attrs:
            if key.startswith("on"):
                continue
            rendered.append(key if value is None else f'{key}="{html.escape(value, quote=True)}"')
        suffix = (" " + " ".join(rendered)) if rendered else ""
        self.output.append(f"<{tag}{suffix}>")

    def handle_endtag(self, tag):
        if self.blocked_depth:
            self.blocked_depth -= 1
            return
        if tag not in self.void_tags:
            self.output.append(f"</{tag}>")

    def handle_data(self, data):
        if not self.blocked_depth:
            self.output.append(data)

    def handle_entityref(self, name):
        if not self.blocked_depth:
            self.output.append(f"&{name};")

    def handle_charref(self, name):
        if not self.blocked_depth:
            self.output.append(f"&#{name};")

    def handle_comment(self, data):
        if not self.blocked_depth:
            self.output.append(f"<!--{data}-->")


class RecipeStructureParser(HTMLParser):
    """Extract ingredients and cooking steps already present in a recipe."""

    ingredient_heading = re.compile(
        r"ingredients?|(?:everything|what).{0,30}need|재료|준비물|필요한.{0,15}재료",
        re.I,
    )
    instruction_heading = re.compile(
        r"step.by.step|prepar(?:ation|ing)|cooking (?:process|method|methods)|"
        r"let.?s (?:create|cook|make)|make some magic|만들|끓이|조리|요리|과정|방법|단계|마법",
        re.I,
    )

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.capture = ""
        self.buffer: list[str] = []
        self.blocks: list[tuple[str, str]] = []

    def handle_starttag(self, tag, attrs):
        if tag in {"h2", "h3", "li", "p"}:
            self.capture = tag
            self.buffer = []

    def handle_data(self, data):
        if self.capture:
            self.buffer.append(data)

    def handle_endtag(self, tag):
        if tag != self.capture:
            return
        text = re.sub(r"\s+", " ", " ".join(self.buffer)).strip()
        if text:
            self.blocks.append((tag, text))
        self.capture = ""
        self.buffer = []


def clean_text(value: str) -> str:
    value = html.unescape(value or "")
    value = re.sub(r"<[^>]+>", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def truncate_text(value: str, limit: int) -> str:
    value = clean_text(value)
    if len(value) <= limit:
        return value
    shortened = value[: limit + 1].rsplit(" ", 1)[0].rstrip(".,;:")
    return (shortened or value[:limit].rstrip(".,;:")) + "…"


def clean_content(value: str) -> str:
    parser = ContentSanitizer()
    parser.feed(value or "")
    parser.close()
    return "".join(parser.output).strip()


def apply_post_overrides(post: dict) -> dict:
    override = POST_OVERRIDES.get(post["slug"])
    if not override:
        return post
    updated = dict(post)
    updated["title"] = override["title"]
    updated["excerpt"] = override["excerpt"]
    content = override.get("content", updated.get("content", ""))
    for old, new in override.get("replacements", []):
        content = content.replace(old, new)
    updated["content"] = content + override.get("append", "")
    return updated


def dish_name(post: dict) -> str:
    """Return a plain dish name without inherited promotional wording."""

    override = POST_OVERRIDES.get(post["slug"], {})
    if override.get("title"):
        title = clean_text(override["title"])
        return re.split(r"\s+Recipe(?::|$)", title, maxsplit=1, flags=re.I)[0].strip()

    full = clean_text(post["title"]).strip('"“”')
    if post["language"].startswith("ko"):
        dish = re.split(r"\s*[:–—]\s*", full, maxsplit=1)[0]
        dish = re.sub(r"^(?:완벽한|맛있는|최고의|정통)\s+", "", dish)
        dish = re.sub(r"^한국식\s+", "", dish)
        dish = re.sub(r"\s*만들기$", "", dish)
        return dish.strip() or "한식"

    if ":" in full:
        dish = full.split(":", 1)[0]
    else:
        dish = unquote(post["slug"]).replace("-kr", "").replace("-", " ").title()
    dish = re.sub(r"^(?:The\s+)?(?:Perfect|Ultimate|Best)\s+(?:Korean\s+)?", "", dish, flags=re.I)
    return dish.strip('"“” ') or "Korean Food"


def public_title(post: dict) -> str:
    override = POST_OVERRIDES.get(post["slug"], {})
    if override.get("title"):
        return clean_text(override["title"])
    dish = dish_name(post)
    return f"{dish} 레시피" if post["language"].startswith("ko") else f"{dish} Recipe"


def public_description(post: dict) -> str:
    override = POST_OVERRIDES.get(post["slug"], {})
    if override.get("excerpt"):
        return clean_text(override["excerpt"])
    dish = dish_name(post)
    if post["language"].startswith("ko"):
        return f"{dish}의 재료와 조리 순서, 간을 맞추는 방법과 함께 먹기 좋은 메뉴를 확인하세요."
    return f"Learn the ingredients, cooking order, seasoning notes, and serving ideas for {dish}."


def unique_text(items: list[str], limit: int) -> list[str]:
    result = []
    seen = set()
    for item in items:
        normalized = clean_text(item)
        key = normalized.casefold()
        if not normalized or key in seen:
            continue
        seen.add(key)
        result.append(normalized)
        if len(result) == limit:
            break
    return result


def recipe_details(post: dict) -> tuple[list[str], list[str]]:
    parser = RecipeStructureParser()
    parser.feed(post.get("content", ""))
    parser.close()
    ingredient_start = next(
        (index for index, (tag, text) in enumerate(parser.blocks)
         if tag in {"h2", "h3"} and parser.ingredient_heading.search(text)),
        None,
    )
    instruction_start = next(
        (index for index, (tag, text) in enumerate(parser.blocks)
         if tag in {"h2", "h3"} and parser.instruction_heading.search(text)
         and (ingredient_start is None or index > ingredient_start)),
        None,
    )
    ingredients = []
    if ingredient_start is not None:
        end = instruction_start if instruction_start is not None else len(parser.blocks)
        ingredients = [text for tag, text in parser.blocks[ingredient_start + 1:end] if tag == "li"]
    instructions = []
    if instruction_start is not None:
        end = len(parser.blocks)
        for index in range(instruction_start + 1, len(parser.blocks)):
            tag, text = parser.blocks[index]
            if tag == "h2" and not parser.instruction_heading.search(text):
                end = index
                break
        instructions = [
            text for tag, text in parser.blocks[instruction_start + 1:end]
            if tag in {"li", "p"}
        ]
    return unique_text(ingredients, 80), unique_text(instructions, 80)


def recipe_category(post: dict) -> str:
    title = clean_text(post["title"]).casefold()
    if re.search(r"jjigae|탕|guk|soup|stew|국", title):
        return "Korean soup and stew"
    if re.search(r"naengmyeon|kalguksu|kongguksu|noodle|면|국수", title):
        return "Korean noodles"
    if re.search(r"bibimbap|fried rice|gimbap|kimbap|밥|김밥", title):
        return "Korean rice dish"
    if re.search(r"bulgogi|galbi|barbecue|bbq|구이|불고기", title):
        return "Korean main course"
    return "Korean recipe"


def recipe_keywords(post: dict) -> list[str]:
    dish = dish_name(post)
    content = clean_text(post.get("content", ""))
    hashtags = re.findall(r"#([A-Za-z가-힣][\w가-힣-]+)", content)
    defaults = ["한식", "한식 레시피"] if post["language"].startswith("ko") else ["Korean food", "Korean recipe"]
    return unique_text([dish, *hashtags, *defaults], 12)


def ad_zone(placement: str, ko: bool = False) -> str:
    label = "광고" if ko else "ADVERTISEMENT"
    classes = "ad-zone ad-zone-in-list" if placement == "recipe-archive" else "ad-zone"
    return f'''<aside class="{classes}" data-ad-placement="{placement}" aria-label="{label}">
      <span class="ad-zone-label">{label}</span>
      <ins class="adsbygoogle" style="display:block" data-ad-client="{ADSENSE_PUBLISHER_ID}" data-ad-slot="{ADSENSE_SLOT_ID}" data-ad-format="auto" data-full-width-responsive="true"></ins>
      <script>(window.adsbygoogle=window.adsbygoogle||[]).push({{}});</script>
    </aside>'''


def site_header(lang: str, alternate_url: str = "") -> str:
    ko = lang == "ko"
    prefix = "/ko" if ko else ""
    alternate = alternate_url or ("/" if ko else "/ko/")
    labels = {
        "recipes": "레시피" if ko else "Recipes",
        "stories": "이야기" if ko else "Stories",
        "guide": "한식 가이드" if ko else "Food Guide",
        "about": "소개" if ko else "About",
        "contact": "문의" if ko else "Contact",
        "find": "레시피 찾기" if ko else "Find a recipe",
        "menu": "메뉴" if ko else "Menu",
        "language": "EN" if ko else "한국어",
    }
    announcement = "차분하게 정리한 한식 레시피와 조리 가이드" if ko else "Practical Korean recipes and cooking guides"
    return f'''<div class="announcement">Korean food, remembered and shared <span>·</span> {announcement}</div>
    <header class="site-header">
      <a class="wordmark" href="{prefix}/" aria-label="KFOOD Journal home">KFOOD <em>Journal</em></a>
      <button class="menu-button" aria-expanded="false" aria-controls="primary-nav">{labels["menu"]}</button>
      <nav id="primary-nav" class="primary-nav" aria-label="Primary navigation">
        <a href="{prefix}/recipes/">{labels["recipes"]}</a><a href="{prefix}/stories/">{labels["stories"]}</a><a href="{prefix}/food-guide/">{labels["guide"]}</a><a href="{prefix}/about/">{labels["about"]}</a><a href="{prefix}/contact/">{labels["contact"]}</a>
      </nav>
      <a class="language-link" href="{html.escape(alternate, quote=True)}" lang="{"en" if ko else "ko"}">{labels["language"]}</a>
      <a class="search-link" href="{prefix}/recipes/">{labels["find"]} <span>↗</span></a>
    </header>'''


def site_footer(lang: str) -> str:
    ko = lang == "ko"
    prefix = "/ko" if ko else ""
    about = "소개" if ko else "About"
    contact = "문의" if ko else "Contact"
    privacy = "개인정보처리방침" if ko else "Privacy"
    return f'''<footer class="site-footer route-footer"><a class="wordmark" href="{prefix}/">KFOOD <em>Journal</em></a><p>© 2026 KFOOD Journal. Korean flavors, globally shared.</p><div><a href="{prefix}/about/">{about}</a><a href="{prefix}/contact/">{contact}</a><a href="{prefix}/privacy/">{privacy}</a></div></footer>'''


def insert_article_ad(content: str, ko: bool) -> str:
    headings = list(re.finditer(r"<h2\b", content, re.I))
    if not headings:
        return content + ad_zone("recipe-article", ko)
    anchor = headings[max(1, len(headings) // 2)] if len(headings) > 1 else headings[0]
    return content[:anchor.start()] + ad_zone("recipe-article", ko) + content[anchor.start():]


def recipe_links(post: dict, posts: list[dict]) -> tuple[str, str]:
    lang = "ko" if post["language"].startswith("ko") else "en"
    selected = [item for item in posts if item["language"].startswith(lang) and item["slug"] not in CANONICAL_ALIASES]
    current = selected.index(post) if post in selected else 0
    previous = selected[current - 1] if current else selected[-1]
    following = selected[(current + 1) % len(selected)]
    candidates = [item for item in selected if item is not post]
    related = [candidates[(current + offset) % len(candidates)] for offset in range(min(3, len(candidates)))]
    previous_label = "이전 레시피" if lang == "ko" else "Previous recipe"
    next_label = "다음 레시피" if lang == "ko" else "Next recipe"
    related_label = "함께 볼 레시피" if lang == "ko" else "Related recipes"
    pager = f'''<nav class="article-pager" aria-label="Recipe pagination">
      <a rel="prev" href="{html.escape(urlparse(previous["url"]).path, quote=True)}"><small>← {previous_label}</small><strong>{html.escape(public_title(previous))}</strong></a>
      <a rel="next" href="{html.escape(urlparse(following["url"]).path, quote=True)}"><small>{next_label} →</small><strong>{html.escape(public_title(following))}</strong></a>
    </nav>'''
    cards = "".join(
        f'<a href="{html.escape(urlparse(item["url"]).path, quote=True)}"><span>{index:02d}</span><strong>{html.escape(public_title(item))}</strong></a>'
        for index, item in enumerate(related, 1)
    )
    related_html = f'<section class="related-recipes"><p class="article-kicker">{related_label}</p><div>{cards}</div></section>'
    return pager, related_html


def seo_title(post: dict) -> str:
    override = POST_OVERRIDES.get(post["slug"], {})
    if override.get("seo_title"):
        return override["seo_title"]
    return f"{public_title(post)} | KFOOD Journal"


def canonical_url(post: dict, posts_by_slug: dict[str, dict]) -> str:
    alias_target = CANONICAL_ALIASES.get(post["slug"])
    return posts_by_slug[alias_target]["url"] if alias_target else post["url"]


def alternate_links(post: dict, posts_by_slug: dict[str, dict]) -> tuple[str, str]:
    slug = post["slug"]
    links = []
    alternate_url = ""
    if post["language"].startswith("ko"):
        en_slug = KO_TO_EN.get(slug)
        if en_slug and en_slug in posts_by_slug:
            alternate_url = posts_by_slug[en_slug]["url"]
            links.append(f'<link rel="alternate" hreflang="en" href="{html.escape(alternate_url)}">')
        links.append(f'<link rel="alternate" hreflang="ko" href="{html.escape(canonical_url(post, posts_by_slug))}">')
    else:
        ko_slug = EN_TO_KO.get(slug)
        links.append(f'<link rel="alternate" hreflang="en" href="{html.escape(canonical_url(post, posts_by_slug))}">')
        if ko_slug and ko_slug in posts_by_slug:
            alternate_url = posts_by_slug[ko_slug]["url"]
            links.append(f'<link rel="alternate" hreflang="ko" href="{html.escape(alternate_url)}">')
    return "".join(links), alternate_url


def recipe_schema(post: dict, canonical: str) -> str:
    image = post.get("image", "")
    if image.startswith("/"):
        image = SITE + image
    data = {
        "@context": "https://schema.org",
        "@type": "Recipe",
        "@id": canonical + "#recipe",
        "mainEntityOfPage": canonical,
        "name": public_title(post),
        "description": truncate_text(public_description(post), 300),
        "image": [image] if image else [],
        "author": {"@type": "Organization", "name": "KFOOD Journal", "url": SITE + "/about/"},
        "datePublished": post.get("date"),
        "recipeCuisine": "Korean",
        "recipeCategory": recipe_category(post),
        "keywords": recipe_keywords(post),
        "inLanguage": "ko" if post["language"].startswith("ko") else "en",
    }
    ingredients, instructions = recipe_details(post)
    if ingredients:
        data["recipeIngredient"] = ingredients
    if instructions:
        steps = []
        for index, text in enumerate(instructions, 1):
            step_name = text if len(text) <= 110 else text[:107].rsplit(" ", 1)[0] + "…"
            steps.append(
                {
                    "@type": "HowToStep",
                    "position": index,
                    "name": step_name,
                    "text": text,
                    "url": f"{canonical}#recipe-step-{index}",
                    "image": image,
                }
            )
        data["recipeInstructions"] = steps
    data.update(RECIPE_TIMES.get(post["slug"], {}))
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def render(post: dict, posts_by_slug: dict[str, dict]) -> str:
    lang = "ko" if post["language"].startswith("ko") else "en"
    title = public_title(post)
    description = truncate_text(public_description(post), 160)
    canonical = canonical_url(post, posts_by_slug)
    alternates, alternate_url = alternate_links(post, posts_by_slug)
    image = post.get("image", "")
    absolute_image = SITE + image if image.startswith("/") else image
    back = "모든 레시피로 돌아가기" if lang == "ko" else "Back to all recipes"
    category = "한식 레시피" if lang == "ko" else "KOREAN RECIPE"
    recipe_archive = "/ko/recipes/" if lang == "ko" else "/recipes/"
    robots = '<meta name="robots" content="index,follow,max-image-preview:large">'
    body_alternate = f' data-alternate-url="{html.escape(urlparse(alternate_url).path, quote=True)}"' if alternate_url else ""
    lead = f'<img class="article-lead-image" src="{html.escape(image, quote=True)}" alt="{html.escape(title, quote=True)}" decoding="async" fetchpriority="high">' if image else ""
    cleaned_content = insert_article_ad(clean_content(post.get("content", "")), lang == "ko")
    pager, related = recipe_links(post, list(posts_by_slug.values()))
    home_label = "홈" if lang == "ko" else "Home"
    recipes_label = "레시피" if lang == "ko" else "Recipes"
    return f'''<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(seo_title(post))}</title>
  <meta name="description" content="{html.escape(description, quote=True)}">
  {robots}
  <link rel="canonical" href="{html.escape(canonical, quote=True)}">
  {alternates}
  <meta property="og:type" content="article">
  <meta property="og:title" content="{html.escape(title, quote=True)}">
  <meta property="og:description" content="{html.escape(description, quote=True)}">
  <meta property="og:url" content="{html.escape(canonical, quote=True)}">
  <meta property="og:image" content="{html.escape(absolute_image, quote=True)}">
  <meta name="twitter:card" content="summary_large_image">
  <script type="application/ld+json">{recipe_schema(post, canonical)}</script>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/webfontworld/scoredream/SCoreDream.css">
  <link rel="stylesheet" href="/styles.css">
  <link rel="stylesheet" href="/assets/pages.css">
  {ADSENSE_LOADER}
</head>
<body class="page-shell"{body_alternate}>
  <div data-site-header>{site_header(lang, urlparse(alternate_url).path if alternate_url else "")}</div>
  <main data-recipe-detail><article class="article-shell">
    <nav class="breadcrumbs" aria-label="Breadcrumb"><a href="{'/ko/' if lang == 'ko' else '/'}">{home_label}</a><span>›</span><a href="{recipe_archive}">{recipes_label}</a><span>›</span><span aria-current="page">{html.escape(title)}</span></nav>
    <a class="article-back" href="{recipe_archive}">← {back}</a>
    <header class="article-header"><div><p class="article-kicker">{category}</p><h1 class="article-title">{html.escape(title)}</h1><p class="article-meta">{html.escape(post.get("date", ""))} · KFOOD JOURNAL</p></div>{lead}</header>
    <div class="article-body">{cleaned_content}</div>
    {pager}
    {related}
  </article></main>
  <div data-site-footer>{site_footer(lang)}</div>
  <script src="/assets/shared.js"></script>
  <script src="/assets/ads.js"></script>
</body>
</html>
'''


def render_beginner_guide() -> str:
    canonical = SITE + BEGINNER_GUIDE_PATH
    korean_url = SITE + BEGINNER_GUIDE_KO_PATH
    image_url = SITE + BEGINNER_GUIDE_IMAGE
    title = "Korean Cooking for Beginners: A 5-Dish Starter Plan"
    description = (
        "Learn Korean cooking through five approachable dishes, a compact pantry, "
        "a practical cooking order, and direct links to detailed step-by-step recipes."
    )
    schema = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "Article",
            "@id": canonical + "#article",
            "mainEntityOfPage": canonical,
            "headline": title,
            "description": description,
            "image": [image_url],
            "author": {
                "@type": "Organization",
                "name": "KFOOD Journal",
                "url": SITE + "/about/",
            },
            "publisher": {
                "@type": "Organization",
                "name": "KFOOD Journal",
                "url": SITE + "/",
            },
            "datePublished": "2026-07-28",
            "dateModified": "2026-07-28",
            "inLanguage": "en",
        },
        ensure_ascii=False,
        separators=(",", ":"),
    ).replace("</", "<\\/")
    content = f'''
<p class="wp-block-paragraph">Korean cooking becomes much easier when you stop trying to learn an entire cuisine at once. Begin with a small pantry and five dishes that teach different techniques: mixing a sauce, seasoning vegetables, simmering a broth, browning marinated meat, and managing heat.</p>

<p class="wp-block-paragraph">This plan is designed for a first week of cooking. You do not need every Korean ingredient, a crowded table of side dishes, or special cookware. Read each recipe before shopping, check labels for allergens, and adjust seasoning at the end because soy sauce, kimchi, doenjang, and gochujang vary by brand.</p>

<h2 class="wp-block-heading">The Small Korean Pantry to Buy First</h2>
<ul class="wp-block-list">
<li><strong>Short- or medium-grain rice:</strong> the neutral base that balances stronger sauces and soups.</li>
<li><strong>Ganjang (soy sauce):</strong> use the type named in a recipe when possible. Regular brewed soy sauce is the most flexible first bottle.</li>
<li><strong>Doenjang:</strong> fermented soybean paste for stews, soups, and vegetable seasoning.</li>
<li><strong>Gochujang:</strong> fermented chile paste that adds heat, sweetness, salt, and body.</li>
<li><strong>Gochugaru:</strong> Korean red pepper flakes for direct chile flavor without the thickness of gochujang.</li>
<li><strong>Sesame oil and toasted sesame seeds:</strong> fragrant finishing ingredients; a little is usually enough.</li>
<li><strong>Garlic and green onion:</strong> the everyday aromatics that appear across the five dishes below.</li>
</ul>

<p class="wp-block-paragraph">If you cook only one or two recipes, buy the ingredients for those dishes rather than the full list. Store every product according to its package directions and use clean, dry utensils for fermented pastes.</p>

<h2 class="wp-block-heading">Dish 1: Bibimbap Teaches Balance and Preparation</h2>
<p class="wp-block-paragraph"><a href="/bibimbap/">Classic bibimbap</a> is a useful first dish because the individual parts are forgiving. Prepare rice, season two or three vegetables separately, add an egg or another protein, and mix with gochujang at the table. The goal is not a perfect restaurant arrangement; it is learning how salty, sweet, spicy, fresh, and toasted flavors balance in one bowl.</p>

<p class="wp-block-paragraph">After you are comfortable with the basic bowl, try <a href="/dolsot-bibimbap/">dolsot bibimbap</a>. The hot bowl adds a second lesson: moisture control and patient heat create the crisp nurungji layer.</p>

<h2 class="wp-block-heading">Dish 2: Pajeon Teaches Batter and Pan Heat</h2>
<p class="wp-block-paragraph"><a href="/pajeon/">Pajeon</a> shows how pan temperature changes texture. Start with a thin layer of batter and enough oil to make good contact with the pan. Wait until the underside is set before turning. If the center stays soft while the outside darkens, make the next pancake thinner or lower the heat slightly.</p>

<p class="wp-block-paragraph">Serve it with a simple soy-and-vinegar dipping sauce. This is also a practical place to use leftover green onions and small amounts of vegetables from other recipes.</p>

<h2 class="wp-block-heading">Dish 3: Bulgogi Teaches Marinade Control</h2>
<p class="wp-block-paragraph"><a href="/bulgogi/">Bulgogi</a> introduces a soy-based marinade and fast cooking. Slice the meat thinly and do not overcrowd the pan. Too much liquid or too many pieces at once will steam the meat instead of browning it. Cook in batches and add delicate vegetables near the end.</p>

<p class="wp-block-paragraph">Taste the cooked marinade before adding extra sugar or soy sauce. A balanced bulgogi should be savory and lightly sweet, not covered by a thick sauce.</p>

{ad_zone("content")}

<h2 class="wp-block-heading">Dish 4: Doenjang Jjigae Teaches Layered Seasoning</h2>
<p class="wp-block-paragraph"><a href="/doenjang-jjigae/">Doenjang jjigae</a> is a compact lesson in building broth. Dissolve a modest amount of doenjang first, simmer firm vegetables until nearly tender, then add quick-cooking ingredients such as tofu and green onion. Because doenjang differs greatly by brand, make the final salt adjustment only after the stew has simmered.</p>

<p class="wp-block-paragraph">If dried anchovy is unavailable or unsuitable for your diet, kelp and dried mushrooms can provide a satisfying alternative broth. The flavor will be different, but the cooking sequence remains useful.</p>

<h2 class="wp-block-heading">Dish 5: Godeungeo Gui Teaches Timing</h2>
<p class="wp-block-paragraph"><a href="/godeungeo-gui/">Godeungeo gui</a> is deliberately simple: salt, dry the surface, and cook until the skin is crisp and the thickest part of the fish flakes. It teaches one of the most transferable kitchen habits—preparing the ingredient correctly before heat is applied.</p>

<p class="wp-block-paragraph">Use skin-on fillets if a whole fish feels difficult. Serve with rice, kimchi, and one seasoned vegetable rather than trying to prepare a large restaurant-style spread.</p>

<h2 class="wp-block-heading">A Practical Cooking Order</h2>
<ol class="wp-block-list">
<li><strong>Read the whole recipe.</strong> Note soaking, marinating, and cooling time before you begin.</li>
<li><strong>Cook rice first.</strong> It can rest covered while you prepare the main dish.</li>
<li><strong>Make cold or room-temperature components.</strong> Dipping sauces and seasoned vegetables can wait.</li>
<li><strong>Start soups and stews.</strong> Use their simmering time to prepare garnishes and wash tools.</li>
<li><strong>Cook fast items last.</strong> Pancakes, bulgogi, grilled fish, and fried eggs are best served immediately.</li>
</ol>

<h2 class="wp-block-heading">Common Beginner Mistakes</h2>
<ul class="wp-block-list">
<li><strong>Buying too many sauces:</strong> learn the role of a few staples before adding specialty products.</li>
<li><strong>Seasoning only at the beginning:</strong> fermented ingredients concentrate as they simmer, so taste again near the end.</li>
<li><strong>Substituting chile flakes one-for-one:</strong> ordinary flakes may be hotter or more bitter than gochugaru. Begin with less.</li>
<li><strong>Crowding the pan:</strong> excess moisture prevents browning in bulgogi, pancakes, and fish.</li>
<li><strong>Trying to make too many banchan:</strong> rice, one main dish, kimchi, and one vegetable side already make a complete home meal.</li>
</ul>

<h2 class="wp-block-heading">Where to Go Next</h2>
<p class="wp-block-paragraph">Once these five techniques feel familiar, choose the next recipe by method rather than difficulty. For a spicy beef broth, cook <a href="/yukgaejang/">yukgaejang</a>. For a soft-tofu stew, try <a href="/sundubu-jjigae/">sundubu jjigae</a>. For a cold noodle lesson, make <a href="/naengmyeon/">naengmyeon</a>. You can also review the broader <a href="/food-guide/">Korean food guide</a> for seasoning, meal structure, and shopping terminology.</p>
'''
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)} | KFOOD Journal</title>
  <meta name="description" content="{html.escape(description, quote=True)}">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <link rel="canonical" href="{canonical}">
  <link rel="alternate" hreflang="en" href="{canonical}">
  <link rel="alternate" hreflang="ko" href="{korean_url}">
  <link rel="alternate" hreflang="x-default" href="{canonical}">
  <meta property="og:type" content="article">
  <meta property="og:title" content="{html.escape(title, quote=True)}">
  <meta property="og:description" content="{html.escape(description, quote=True)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{image_url}">
  <meta property="og:image:width" content="1600">
  <meta property="og:image:height" content="900">
  <meta name="twitter:card" content="summary_large_image">
  <script type="application/ld+json">{schema}</script>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/webfontworld/scoredream/SCoreDream.css">
  <link rel="stylesheet" href="/styles.css">
  <link rel="stylesheet" href="/assets/pages.css">
  {ADSENSE_LOADER}
</head>
<body class="page-shell" data-alternate-url="{BEGINNER_GUIDE_KO_PATH}">
  <div data-site-header>{site_header("en", BEGINNER_GUIDE_KO_PATH)}</div>
  <main><article class="article-shell">
    <nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>›</span><a href="/food-guide/">Food Guide</a><span>›</span><span aria-current="page">{html.escape(title)}</span></nav>
    <a class="article-back" href="/food-guide/">← Back to the food guide</a>
    <header class="article-header"><div><p class="article-kicker">KOREAN COOKING 101</p><h1 class="article-title">{html.escape(title)}</h1><p class="article-meta">2026-07-28 · KFOOD JOURNAL</p></div><img class="article-lead-image" src="{BEGINNER_GUIDE_IMAGE}" width="1600" height="900" alt="Bibimbap, pajeon, bulgogi, doenjang jjigae, and grilled mackerel on a Korean table" decoding="async" fetchpriority="high"></header>
    <div class="article-body">{content}</div>
    <section class="related-recipes"><p class="article-kicker">START COOKING</p><div>
      <a href="/dolsot-bibimbap/"><span>01</span><strong>Dolsot Bibimbap</strong></a>
      <a href="/yukgaejang/"><span>02</span><strong>Yukgaejang</strong></a>
      <a href="/godeungeo-gui/"><span>03</span><strong>Godeungeo Gui</strong></a>
    </div></section>
  </article></main>
  <div data-site-footer>{site_footer("en")}</div>
  <script src="/assets/shared.js"></script>
  <script src="/assets/ads.js"></script>
</body>
</html>
'''


def render_beginner_guide_ko() -> str:
    canonical = SITE + BEGINNER_GUIDE_KO_PATH
    english_url = SITE + BEGINNER_GUIDE_PATH
    image_url = SITE + BEGINNER_GUIDE_IMAGE
    title = "한식 요리 입문: 다섯 가지 메뉴로 시작하는 실전 가이드"
    description = (
        "비빔밥, 파전, 불고기, 된장찌개, 고등어구이로 한식의 기본 양념과 "
        "조리 순서, 불 조절을 익히는 초보자용 가이드입니다."
    )
    schema = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "Article",
            "@id": canonical + "#article",
            "mainEntityOfPage": canonical,
            "headline": title,
            "description": description,
            "image": [image_url],
            "author": {
                "@type": "Organization",
                "name": "KFOOD Journal",
                "url": SITE + "/ko/about/",
            },
            "publisher": {
                "@type": "Organization",
                "name": "KFOOD Journal",
                "url": SITE + "/ko/",
            },
            "datePublished": "2026-07-28",
            "dateModified": "2026-07-28",
            "inLanguage": "ko",
        },
        ensure_ascii=False,
        separators=(",", ":"),
    ).replace("</", "<\\/")
    content = f'''
<p class="wp-block-paragraph">한식을 처음부터 전부 배우려고 하면 어렵게 느껴집니다. 양념장을 섞고, 채소를 무치고, 국물을 끓이고, 양념한 고기를 굽고, 불을 조절하는 법을 각각 익힐 수 있는 다섯 가지 메뉴부터 시작해 보세요.</p>

<p class="wp-block-paragraph">이 가이드는 한식을 처음 요리하는 일주일을 위한 계획입니다. 모든 한식 재료나 특별한 조리도구, 많은 반찬이 필요하지 않습니다. 장을 보기 전에 레시피를 끝까지 읽고 알레르기 유발 성분을 확인하세요. 간장, 김치, 된장, 고추장은 제품마다 염도와 맛이 다르므로 마지막에 간을 조절하는 것이 안전합니다.</p>

<h2 class="wp-block-heading">처음 준비할 작은 한식 기본 재료</h2>
<ul class="wp-block-list">
<li><strong>단립종 또는 중립종 쌀:</strong> 진한 양념과 국물의 맛을 받쳐 주는 기본 재료입니다.</li>
<li><strong>간장:</strong> 레시피에 종류가 적혀 있다면 그 간장을 사용하고, 첫 한 병은 활용도가 높은 양조간장이 편리합니다.</li>
<li><strong>된장:</strong> 찌개와 국, 나물 양념에 깊은 감칠맛을 더하는 발효 콩장입니다.</li>
<li><strong>고추장:</strong> 매운맛과 단맛, 짠맛, 농도를 함께 더하는 발효 고추장입니다.</li>
<li><strong>고춧가루:</strong> 고추장처럼 걸쭉해지지 않으면서 선명한 매운맛을 냅니다.</li>
<li><strong>참기름과 볶은 참깨:</strong> 향을 살리는 마무리 재료이므로 적은 양부터 넣습니다.</li>
<li><strong>마늘과 대파:</strong> 아래 다섯 가지 메뉴에 두루 쓰이는 기본 향신 채소입니다.</li>
</ul>

<p class="wp-block-paragraph">한두 가지 메뉴만 만들 예정이라면 전체 목록을 한꺼번에 사지 말고 해당 레시피에 필요한 재료만 준비하세요. 모든 제품은 포장지의 보관 방법을 따르고, 된장과 고추장은 깨끗하고 마른 도구로 덜어 사용합니다.</p>

<h2 class="wp-block-heading">첫 번째: 비빔밥으로 균형과 준비 순서 익히기</h2>
<p class="wp-block-paragraph"><a href="/bibimbap-2/">비빔밥</a>은 각각의 재료를 따로 준비할 수 있어 초보자가 시작하기 좋습니다. 밥을 짓고, 두세 가지 채소를 각각 무친 뒤 달걀이나 다른 단백질을 올리고 식탁에서 고추장과 비벼 보세요. 식당처럼 완벽하게 담는 것보다 짠맛, 단맛, 매운맛, 신선한 맛과 고소한 맛의 균형을 익히는 것이 목적입니다.</p>

<p class="wp-block-paragraph">기본 비빔밥이 익숙해지면 <a href="/dolsot-bibimbap-kr/">돌솥비빔밥</a>에 도전해 보세요. 재료의 물기를 조절하고 서두르지 않고 가열하면 바삭한 누룽지가 만들어집니다.</p>

<h2 class="wp-block-heading">두 번째: 파전으로 반죽과 팬 온도 익히기</h2>
<p class="wp-block-paragraph"><a href="/pajeon-kr/">파전</a>은 팬의 온도가 식감에 어떤 영향을 주는지 보여 줍니다. 반죽을 얇게 펴고 팬과 충분히 닿도록 기름을 두른 뒤, 아랫면이 완전히 굳을 때까지 기다렸다가 뒤집으세요. 겉은 빠르게 타는데 가운데가 질다면 다음 장은 더 얇게 펴거나 불을 조금 낮춥니다.</p>

<p class="wp-block-paragraph">간장과 식초를 섞은 간단한 양념장을 곁들이면 됩니다. 다른 요리를 만들고 남은 대파와 소량의 채소를 활용하기에도 좋습니다.</p>

<h2 class="wp-block-heading">세 번째: 불고기로 양념과 굽기 익히기</h2>
<p class="wp-block-paragraph"><a href="/bulgogi-2/">불고기</a>는 간장 양념과 빠른 굽기를 배우는 메뉴입니다. 고기를 얇게 썰고 팬을 가득 채우지 마세요. 양념물이 많거나 고기를 한꺼번에 넣으면 갈색으로 구워지지 않고 찌듯 익습니다. 나누어 굽고 빨리 익는 채소는 마지막에 넣습니다.</p>

<p class="wp-block-paragraph">설탕이나 간장을 더 넣기 전에 익힌 양념의 맛을 먼저 확인하세요. 균형 잡힌 불고기는 짭짤하면서 은은하게 달고, 걸쭉한 양념이 고기를 덮지 않습니다.</p>

{ad_zone("content", True)}

<h2 class="wp-block-heading">네 번째: 된장찌개로 간을 쌓는 순서 익히기</h2>
<p class="wp-block-paragraph"><a href="/doenjang-jjigae-kr/">된장찌개</a>는 국물의 맛을 단계별로 만드는 연습입니다. 된장을 적은 양부터 풀고 단단한 채소를 거의 익을 때까지 끓인 다음, 두부와 대파처럼 빨리 익는 재료를 넣으세요. 된장은 제품마다 염도가 크게 다르므로 충분히 끓인 뒤 마지막 간을 맞춥니다.</p>

<p class="wp-block-paragraph">말린 멸치를 구하기 어렵거나 식단에 맞지 않는다면 다시마와 말린 버섯으로 국물을 낼 수 있습니다. 맛은 달라지지만 재료를 넣는 순서를 익히는 데에는 충분합니다.</p>

<h2 class="wp-block-heading">다섯 번째: 고등어구이로 수분과 익힘 정도 익히기</h2>
<p class="wp-block-paragraph"><a href="/godeungeo-gui/">고등어구이</a>는 소금을 뿌리고, 표면의 물기를 닦고, 껍질은 바삭하고 가장 두꺼운 살은 쉽게 갈라질 때까지 굽는 단순한 메뉴입니다. 불을 사용하기 전에 재료를 알맞게 준비하는 습관을 익힐 수 있습니다.</p>

<p class="wp-block-paragraph">통생선이 부담스럽다면 껍질이 붙은 토막이나 필레를 사용하세요. 식당처럼 많은 반찬을 준비하기보다 밥, 김치, 나물 한 가지와 함께 내면 충분합니다.</p>

<h2 class="wp-block-heading">실전 조리 순서</h2>
<ol class="wp-block-list">
<li><strong>레시피를 끝까지 읽습니다.</strong> 불리기, 재우기, 식히기에 필요한 시간을 먼저 확인합니다.</li>
<li><strong>밥부터 짓습니다.</strong> 주 요리를 준비하는 동안 뚜껑을 덮은 채 뜸을 들일 수 있습니다.</li>
<li><strong>차갑게 먹는 재료를 준비합니다.</strong> 양념장과 나물은 먼저 만들어 두어도 됩니다.</li>
<li><strong>국과 찌개를 끓입니다.</strong> 끓는 동안 고명과 다른 재료를 손질하고 도구를 정리합니다.</li>
<li><strong>빨리 익는 메뉴는 마지막에 조리합니다.</strong> 전, 불고기, 생선구이, 달걀부침은 완성 직후가 가장 맛있습니다.</li>
</ol>

<h2 class="wp-block-heading">초보자가 자주 하는 실수</h2>
<ul class="wp-block-list">
<li><strong>양념을 너무 많이 사는 것:</strong> 기본 재료 몇 가지의 역할을 익힌 뒤 필요한 제품을 추가합니다.</li>
<li><strong>처음에만 간을 보는 것:</strong> 발효 양념은 끓이면서 맛이 진해지므로 마지막에 다시 확인합니다.</li>
<li><strong>다른 고춧가루를 같은 양으로 바꾸는 것:</strong> 일반 칠리 플레이크는 더 맵거나 쓴맛이 날 수 있으므로 적은 양부터 넣습니다.</li>
<li><strong>팬을 가득 채우는 것:</strong> 수분이 빠져나가지 못하면 불고기, 전, 생선이 노릇하게 구워지지 않습니다.</li>
<li><strong>반찬을 너무 많이 만들려는 것:</strong> 밥, 주 요리 하나, 김치, 채소 반찬 하나면 충분한 집밥이 됩니다.</li>
</ul>

<h2 class="wp-block-heading">다음에 만들 메뉴</h2>
<p class="wp-block-paragraph">다섯 가지 조리법이 익숙해지면 난이도보다 조리 방식에 따라 다음 메뉴를 골라 보세요. 얼큰한 쇠고기 국물은 <a href="/yukgaejang-kr/">육개장</a>, 부드러운 두부찌개는 <a href="/sundubu-jjigae-kr/">순두부찌개</a>, 차가운 면 요리는 <a href="/naengmyeon-kr/">냉면</a>으로 이어갈 수 있습니다. 양념과 식사 구성, 장보기 용어는 <a href="/ko/food-guide/">한식 가이드</a>에서 더 자세히 확인하세요.</p>
'''
    return f'''<!doctype html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)} | KFOOD Journal</title>
  <meta name="description" content="{html.escape(description, quote=True)}">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <link rel="canonical" href="{canonical}">
  <link rel="alternate" hreflang="en" href="{english_url}">
  <link rel="alternate" hreflang="ko" href="{canonical}">
  <link rel="alternate" hreflang="x-default" href="{english_url}">
  <meta property="og:type" content="article">
  <meta property="og:locale" content="ko_KR">
  <meta property="og:title" content="{html.escape(title, quote=True)}">
  <meta property="og:description" content="{html.escape(description, quote=True)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{image_url}">
  <meta property="og:image:width" content="1600">
  <meta property="og:image:height" content="900">
  <meta name="twitter:card" content="summary_large_image">
  <script type="application/ld+json">{schema}</script>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/webfontworld/scoredream/SCoreDream.css">
  <link rel="stylesheet" href="/styles.css">
  <link rel="stylesheet" href="/assets/pages.css">
  {ADSENSE_LOADER}
</head>
<body class="page-shell" data-alternate-url="{BEGINNER_GUIDE_PATH}">
  <div data-site-header>{site_header("ko", BEGINNER_GUIDE_PATH)}</div>
  <main><article class="article-shell">
    <nav class="breadcrumbs" aria-label="이동 경로"><a href="/ko/">홈</a><span>›</span><a href="/ko/food-guide/">한식 가이드</a><span>›</span><span aria-current="page">{html.escape(title)}</span></nav>
    <a class="article-back" href="/ko/food-guide/">← 한식 가이드로 돌아가기</a>
    <header class="article-header"><div><p class="article-kicker">한식 요리 입문</p><h1 class="article-title">{html.escape(title)}</h1><p class="article-meta">2026-07-28 · KFOOD JOURNAL</p></div><img class="article-lead-image" src="{BEGINNER_GUIDE_IMAGE}" width="1600" height="900" alt="비빔밥, 파전, 불고기, 된장찌개, 고등어구이로 차린 한식 상차림" decoding="async" fetchpriority="high"></header>
    <div class="article-body">{content}</div>
    <section class="related-recipes"><p class="article-kicker">다음 요리 시작하기</p><div>
      <a href="/dolsot-bibimbap-kr/"><span>01</span><strong>돌솥비빔밥</strong></a>
      <a href="/yukgaejang-kr/"><span>02</span><strong>육개장</strong></a>
      <a href="/godeungeo-gui/"><span>03</span><strong>고등어구이</strong></a>
    </div></section>
  </article></main>
  <div data-site-footer>{site_footer("ko")}</div>
  <script src="/assets/shared.js"></script>
  <script src="/assets/ads.js"></script>
</body>
</html>
'''


def render_archive(posts: list[dict], lang: str, canonical: str) -> str:
    ko = lang == "ko"
    selected = [post for post in posts if post["language"] == lang and post["slug"] not in CANONICAL_ALIASES]
    title = "한식 레시피 | KFOOD Journal" if ko else "Korean Recipes | KFOOD Journal"
    description = "집에서 만들 수 있는 한식 레시피를 음식 이름, 재료와 함께 찾아보세요." if ko else "Browse approachable Korean recipes with ingredients, context, and step-by-step cooking guidance."
    kicker = "한식 레시피 아카이브" if ko else "THE RECIPE ARCHIVE"
    heading = "오늘은<br><i>한식을 요리해요.</i>" if ko else "Cook <i>Korean.</i>"
    summary = "익숙한 집밥부터 새롭게 발견하는 메뉴까지, 음식의 이름과 배경을 지키며 친절하게 안내합니다." if ko else "Start with familiar comfort food or discover something new. Every recipe preserves its Korean name, context, and character."
    placeholder = "음식 이름이나 재료로 검색하세요…" if ko else "Search by dish or ingredient…"
    search_label = "레시피 검색" if ko else "Search recipes"
    rows = []
    items = []
    for index, post in enumerate(selected, 1):
        post_title = public_title(post)
        excerpt = truncate_text(public_description(post), 150)
        path = urlparse(post["url"]).path
        rows.append(f'<a class="recipe-row" href="{html.escape(path, quote=True)}"><span class="number">{index:02d}</span><div><h2>{html.escape(post_title)}</h2><p>{html.escape(excerpt)}</p></div><time>{html.escape(post.get("date", ""))}</time><b>↗</b></a>')
        if index == 8:
            rows.append(ad_zone("recipe-archive", ko))
        items.append({"@type": "ListItem", "position": index, "url": post["url"], "name": post_title})
    schema = json.dumps({"@context": "https://schema.org", "@type": "ItemList", "itemListElement": items}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'''<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(description, quote=True)}">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <link rel="canonical" href="{html.escape(canonical, quote=True)}">
  <link rel="alternate" hreflang="en" href="{SITE}/recipes/">
  <link rel="alternate" hreflang="ko" href="{SITE}/ko/recipes/">
  <link rel="alternate" hreflang="x-default" href="{SITE}/recipes/">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{html.escape(title, quote=True)}">
  <meta property="og:description" content="{html.escape(description, quote=True)}">
  <meta property="og:url" content="{html.escape(canonical, quote=True)}">
  <meta property="og:image" content="{SITE}{BEGINNER_GUIDE_IMAGE}">
  <meta name="twitter:card" content="summary_large_image">
  <script type="application/ld+json">{schema}</script>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/webfontworld/scoredream/SCoreDream.css">
  <link rel="stylesheet" href="/styles.css">
  <link rel="stylesheet" href="/assets/pages.css">
  {ADSENSE_LOADER}
</head>
<body class="page-shell" data-alternate-url="{'/recipes/' if ko else '/ko/recipes/'}">
  <div data-site-header>{site_header(lang, "/recipes/" if ko else "/ko/recipes/")}</div>
  <main>
    <section class="page-hero"><div><p class="eyebrow">{kicker}</p><h1>{heading}</h1></div><div class="page-hero-copy"><strong><span data-recipe-count>{len(selected)}</span> {'개의 레시피 · 집에서 쉽게' if ko else 'RECIPES · CLEAR STEPS FOR HOME COOKS'}</strong>{summary}</div></section>
    <section class="content-section"><div class="filter-bar"><label class="sr-only" for="recipe-search">{search_label}</label><input id="recipe-search" data-recipe-search placeholder="{placeholder}"></div><div class="recipe-list" data-recipe-list>{''.join(rows)}</div></section>
  </main>
  <div data-site-footer>{site_footer(lang)}</div>
  <script src="/assets/shared.js"></script>
  <script src="/assets/ads.js"></script>
  <script src="/assets/recipes.js?v=20260721-static"></script>
</body>
</html>
'''


def write_sitemap(posts: list[dict], posts_by_slug: dict[str, dict]) -> None:
    static_pages = ["/", "/recipes/", "/stories/", "/food-guide/", BEGINNER_GUIDE_PATH, "/about/", "/contact/", "/privacy/", "/ko/", "/ko/recipes/", "/ko/stories/", "/ko/food-guide/", BEGINNER_GUIDE_KO_PATH, "/ko/about/", "/ko/contact/", "/ko/privacy/"]
    urls = [(SITE + path, STATIC_PAGE_LASTMOD) for path in static_pages]
    for post in posts:
        if post["slug"] in CANONICAL_ALIASES:
            continue
        override = POST_OVERRIDES.get(post["slug"], {})
        lastmod = override.get("lastmod") or post.get("date") or STATIC_PAGE_LASTMOD
        urls.append((canonical_url(post, posts_by_slug), lastmod))
    body = "\n".join(f"  <url><loc>{html.escape(url)}</loc><lastmod>{lastmod}</lastmod></url>" for url, lastmod in urls)
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}\n</urlset>\n', encoding="utf-8")


def hydrate_static_pages() -> None:
    """Keep ads and crawlable navigation in the raw HTML, not JS-only."""

    content_ad_pages = {
        "index.html",
        "ko/index.html",
        "stories/index.html",
        "ko/stories/index.html",
        "food-guide/index.html",
        "ko/food-guide/index.html",
    }
    static_chrome_pages = {
        "about/index.html",
        "contact/index.html",
        "privacy/index.html",
        "recipe/index.html",
        "stories/index.html",
        "food-guide/index.html",
        "ko/about/index.html",
        "ko/contact/index.html",
        "ko/privacy/index.html",
        "ko/recipe/index.html",
        "ko/stories/index.html",
        "ko/food-guide/index.html",
    }
    for path in ROOT.rglob("*.html"):
        relative = path.relative_to(ROOT).as_posix()
        value = path.read_text(encoding="utf-8")
        lang = "ko" if relative.startswith("ko/") or 'lang="ko"' in value[:200] else "en"
        value = value.replace("New recipes every week", "Practical Korean recipes and cooking guides")
        value = value.replace("매주 새로운 레시피를 만나보세요", "차분하게 정리한 한식 레시피와 조리 가이드")
        value = value.replace("delivered twice a month", "sent when a new edition is ready")
        value = value.replace("한 달에 두 번 전해드려요", "새로운 편집본이 준비되면 전해드려요")
        if relative in {"index.html", "ko/index.html"}:
            home_images = {
                '<span class="image image-gamjatang"></span>': (
                    '<img class="image" src="/assets/cards/gamjatang-card.jpg" width="1200" height="900" '
                    f'alt="{"감자와 채소를 넣은 감자탕" if lang == "ko" else "Gamjatang pork-bone stew with potatoes and greens"}" '
                    'loading="lazy" decoding="async">'
                ),
                '<span class="image image-bibim"></span>': (
                    '<img class="image" src="/assets/cards/bibim-naengmyeon-card.jpg" width="1200" height="900" '
                    f'alt="{"매콤한 양념과 달걀, 채소를 올린 비빔냉면" if lang == "ko" else "Bibim naengmyeon with spicy sauce, egg, and vegetables"}" '
                    'loading="lazy" decoding="async">'
                ),
                '<span class="image image-miyeok"></span>': (
                    '<img class="image" src="/assets/cards/miyeokguk-card.jpg" width="1200" height="900" '
                    f'alt="{"도자기 그릇에 담은 미역국" if lang == "ko" else "Korean miyeokguk seaweed soup in a ceramic bowl"}" '
                    'loading="lazy" decoding="async">'
                ),
            }
            for old, new in home_images.items():
                value = value.replace(old, new)
        if relative == "ko/index.html" and 'property="og:image"' not in value:
            social_meta = (
                '<meta property="og:type" content="website">'
                '<meta property="og:title" content="KFOOD Journal — 기억하고 나누는 한국의 맛">'
                '<meta property="og:description" content="집에서 따라 하기 쉬운 한식 레시피와 조리 가이드.">'
                '<meta property="og:url" content="https://kfood.bumkok.com/ko/">'
                f'<meta property="og:image" content="{SITE}{BEGINNER_GUIDE_IMAGE}">'
                '<meta name="twitter:card" content="summary_large_image">'
            )
            value = value.replace("</title>", f"</title>{social_meta}", 1)
        if relative in {"about/index.html", "ko/about/index.html"} and 'id="editorial-method"' not in value:
            if lang == "ko":
                editorial_method = '''<section id="editorial-method" class="content-section"><div class="prose-grid"><aside>누가, 어떻게, 왜 쓰는지 밝힙니다.</aside><article><h2>편집 원칙과 검증 범위</h2><p>KFOOD Journal은 기존 레시피 아카이브를 바탕으로 조리 순서, 음식명, 내부 링크와 구조화 데이터를 정리합니다. 새로 확인한 사실은 출처와 확인 범위를 구분하며, 작성자가 제공하지 않은 직접 조리·구매·체험을 만들지 않습니다.</p><p>자동 검사는 제목, canonical, hreflang, 레시피 구조화 데이터, 이미지, 광고 코드와 내부 링크의 기술 오류를 찾습니다. 맛, 분량, 조리 시간처럼 실제 주방 확인이 필요한 항목은 작성자 메모나 확인 기록이 있을 때만 검증됐다고 표시합니다.</p><p>수정이 필요하거나 근거를 제안하려면 <a href="/ko/contact/">문의 페이지</a>로 알려주세요.</p></article></div></section>'''
            else:
                editorial_method = '''<section id="editorial-method" class="content-section"><div class="prose-grid"><aside>We explain who publishes the work, how it is edited, and why it exists.</aside><article><h2>Editorial method and verification limits</h2><p>KFOOD Journal maintains an existing recipe archive and improves cooking order, dish names, internal links, and structured data. New factual corrections are separated from inherited copy, and we do not invent first-hand cooking, purchasing, or tasting experience.</p><p>Automated checks cover titles, canonicals, hreflang, recipe structured data, images, ad code, and internal links. Taste, yield, and timing are described as verified only when the owner has supplied a cooking note or another clear record.</p><p>To suggest a correction or source, use the <a href="/contact/">contact page</a>.</p></article></div></section>'''
            value = value.replace("</main>", editorial_method + "</main>", 1)
        if relative == "stories/index.html":
            story_replacements = {
                'href="#ingredients"': 'href="/korean-cooking-for-beginners/"',
                'href="#people"': 'href="/miyeokguk/"',
                'href="#places"': 'href="/dolsot-bibimbap/"',
                "The pantry that builds Korean flavor": "A five-dish Korean cooking starter plan",
                "Jang, sesame, seaweed, dried anchovies, and the essentials behind everyday cooking.": "Build a small pantry and learn five techniques that carry across everyday Korean cooking.",
                "Remembering halmeoni's cooking": "Why miyeokguk belongs on the birthday table",
                "Family recipes, inherited techniques, and the tastes that travel across generations.": "Read the dish background, ingredients, and cooking sequence for Korean seaweed soup.",
                "Seoul, one neighborhood at a time": "How a stone bowl changes bibimbap",
                "Markets, old-school restaurants, and local dishes worth knowing.": "Learn how heat, moisture, and timing create the crisp rice layer called nurungji.",
            }
            for old, new in story_replacements.items():
                value = value.replace(old, new)
        if relative == "ko/stories/index.html":
            story_replacements = {
                'href="#ingredients"': 'href="/ko/korean-cooking-for-beginners/"',
                'href="#people"': 'href="/miyeokguk-kr/"',
                'href="#places"': 'href="/dolsot-bibimbap-kr/"',
                "한국의 맛을 만드는 식재료": "다섯 가지 메뉴로 시작하는 한식 입문",
                "장, 참기름, 해조류, 멸치 등 매일의 한식에 깊이를 더하는 기본 재료.": "작은 기본 재료 목록과 다섯 가지 조리법으로 한식의 순서를 익힙니다.",
                "할머니의 손맛을 기억하는 법": "생일상에 미역국을 올리는 이유",
                "세대를 지나 이어지는 가족의 레시피와 부엌의 지혜.": "미역국의 배경과 재료, 조리 순서를 한 번에 확인합니다.",
                "서울의 오래된 맛을 찾아서": "돌솥이 비빔밥을 바꾸는 방법",
                "시장과 노포, 동네마다 다르게 살아 있는 지역의 음식.": "불과 수분, 기다리는 시간이 누룽지를 만드는 과정을 살펴봅니다.",
            }
            for old, new in story_replacements.items():
                value = value.replace(old, new)
        route = "/" + relative.removesuffix("index.html")
        if lang == "ko" and route.startswith("/ko/"):
            alternate = route.removeprefix("/ko") or "/"
        else:
            alternate = "/ko" + route
        if "pagead2.googlesyndication.com/pagead/js/adsbygoogle.js" not in value:
            value = value.replace("</head>", f"  {ADSENSE_LOADER}\n</head>", 1)
        value = re.sub(
            r"<div data-site-header>\s*</div>",
            lambda _: f"<div data-site-header>{site_header(lang, alternate)}</div>",
            value,
            count=1,
        )
        value = re.sub(
            r"<div data-site-footer>\s*</div>",
            lambda _: f"<div data-site-footer>{site_footer(lang)}</div>",
            value,
            count=1,
        )
        if relative in static_chrome_pages:
            value = re.sub(
                r"<div data-site-header>.*?</header></div>",
                lambda _: f"<div data-site-header>{site_header(lang, alternate)}</div>",
                value,
                count=1,
                flags=re.S,
            )
            value = re.sub(
                r"<div data-site-footer>.*?</footer></div>",
                lambda _: f"<div data-site-footer>{site_footer(lang)}</div>",
                value,
                count=1,
                flags=re.S,
            )
        if relative in content_ad_pages and "data-ad-placement=" not in value:
            value = value.replace("</main>", f'{ad_zone("content", lang == "ko")}\n</main>', 1)
        path.write_text(value, encoding="utf-8")


def main() -> None:
    posts = [
        apply_post_overrides(post)
        for post in json.loads(DATA_FILE.read_text(encoding="utf-8"))
    ]
    posts_by_slug = {post["slug"]: post for post in posts}
    for post in posts:
        directory = ROOT / unquote(post["slug"])
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "index.html").write_text(render(post, posts_by_slug), encoding="utf-8")
    english_archive = render_archive(posts, "en", SITE + "/recipes/")
    korean_archive = render_archive(posts, "ko", SITE + "/ko/recipes/")
    (ROOT / "recipes/index.html").write_text(english_archive, encoding="utf-8")
    (ROOT / "ko/recipes/index.html").write_text(korean_archive, encoding="utf-8")
    (ROOT / "korean-recipes-en").mkdir(exist_ok=True)
    (ROOT / "korean-recipes-en/index.html").write_text(render_archive(posts, "en", SITE + "/recipes/"), encoding="utf-8")
    (ROOT / "korean-recipes-kr").mkdir(exist_ok=True)
    (ROOT / "korean-recipes-kr/index.html").write_text(render_archive(posts, "ko", SITE + "/ko/recipes/"), encoding="utf-8")
    beginner_guide_dir = ROOT / BEGINNER_GUIDE_PATH.strip("/")
    beginner_guide_dir.mkdir(exist_ok=True)
    (beginner_guide_dir / "index.html").write_text(render_beginner_guide(), encoding="utf-8")
    beginner_guide_ko_dir = ROOT / BEGINNER_GUIDE_KO_PATH.strip("/")
    beginner_guide_ko_dir.mkdir(parents=True, exist_ok=True)
    (beginner_guide_ko_dir / "index.html").write_text(render_beginner_guide_ko(), encoding="utf-8")
    write_sitemap(posts, posts_by_slug)
    (ROOT / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: https://kfood.bumkok.com/sitemap.xml\n", encoding="utf-8")
    (ROOT / "ads.txt").write_text("google.com, pub-5699330365644775, DIRECT, f08c47fec0942fa0\n", encoding="utf-8")
    hydrate_static_pages()
    print(f"Generated {len(posts)} historical recipe routes and sitemap.xml")


if __name__ == "__main__":
    main()
