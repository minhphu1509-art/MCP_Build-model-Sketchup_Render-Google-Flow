const CONTEXT_PRESETS = [
  "Con đường nhỏ nhiều cây xanh, vỉa hè, cột đèn đường, con đường ướt nhẹ, một người đàn ông Việt Nam mặc áo trắng quần trắng thời trang đang di chuyển, hiệu ứng di chuyển nhẹ, xe máy cổ đậu bên đường, lá vàng rơi",
  "Ngõ nhỏ đặc trưng đô thị tại Việt Nam",
  "Con đường nông thôn Bắc Bộ Việt Nam, vườn cây ăn trái",
  "Khu đô thị cao cấp Vinhomes",
  "Đường phố Hà Nội",
  "Đường phố hiện đại với các vệt đèn xe",
  "Con đường đất sình lầy nhiều vũng nước nhỏ",
  "View sông nước thanh bình",
  "Ven hồ thơ mộng",
  "Triền dốc Đà Lạt với rừng thông",
  "Triền đồi đường đi quanh co thơ mộng, cây xanh",
  "Siêu đô thị hiện đại",
  "Khu biệt thự cao cấp",
  "Nhà lô phố liền kề 2 bên có các ngôi nhà hàng xóm, vỉa hè, cây xanh đô thị, cột đèn",
  "Khu quy hoạch dân cư đặc trưng Việt Nam, một số ngôi nhà đang thi công, một số ngôi nhà đã hoàn thiện, xen kẽ là các lô đất trống, đường xá sạch sẽ",
  "Góc ngã tư khu dân cư",
  "Miền Tây sông nước",
  "Ruộng bậc thang Tây Bắc Việt Nam",
  "Khu resort cao cấp ven biển Mỹ Khê, Đà Nẵng",
  "Khu dân cư làng chài Mũi Né, Việt Nam",
  "Một con đường tại Việt Nam",
  "Nông thôn Bắc Bộ Việt Nam",
  "Tây Nguyên, Việt Nam",
  "Phố cổ Hội An",
  "Phố cổ Bao Vinh, Việt Nam",
  "Sapa, Việt Nam",
  "Cao nguyên đá Đồng Văn",
  "Phố đi bộ",
  "Khuôn viên biệt thự sân vườn và tiểu cảnh",
  "Khuôn viên vườn Nhật với bonsai, hồ cá Koi",
  "Khuôn viên sân vườn truyền thống nông thôn Bắc Bộ Việt Nam",
  "Khuôn viên sân vườn biệt thự 1 tầng tại Việt Nam",
  "Khuôn viên nhà vườn",
  "Một con đường tại Việt Nam yên bình nhiều cây xanh, bóng mát, vỉa hè hiện đại",
  "Một con đường làng quê Việt Nam với 2 hàng cây ven đường, xa xa là cánh đồng và núi non thơ mộng",
];

const LIGHTING_PRESETS = [
  "Nắng dịu nhẹ xuyên qua tán lá, tạo bóng đổ loang lổ tự nhiên trên tường và sân",
  "Ánh sáng trong lành phong cách Bắc Âu (Nordic daylight), bầu trời xanh nhạt, bóng đổ mềm tinh khiết",
  "Bình minh sớm sương mỏng, tia nắng nghiêng ấm nhẹ, không khí trong trẻo yên tĩnh",
  "Nắng sáng 8h–9h trong trẻo, tương phản kiến trúc rõ nét, màu sắc trung thực",
  "Nắng trưa nhiệt đới rực rỡ, bóng đổ sắc nét dưới mái hiên và lam che nắng",
  "Giờ vàng hoàng hôn (Golden Hour), ánh nắng cam ấm chiếu xiên làm nổi bật kết cấu vật liệu",
  "Chạng vạng giờ xanh (Blue Hour), bầu trời xanh thẫm hòa quyện ánh đèn nội thất 3000K ấm áp",
  "Trời nhiều mây dịu nhẹ (Soft Overcast), ánh sáng khuếch tán đều, không gắt bóng, tôn vinh màu vật liệu",
  "Sau cơn mưa tạnh, mặt đường và sân đá ướt phản chiếu ánh sáng bầu trời và công trình",
  "Mưa phùn nhẹ lãng mạn, ánh sáng xám bạc dịu, hơi ẩm tự nhiên trên cây cối và kính",
  "Sương mù mờ ảo buổi sáng vùng cao, tia nắng xuyên nhẹ qua lớp sương (volumetric fog)",
  "Ánh sáng ban đêm đô thị, đèn hắt mặt đứng kiến trúc (facade lighting) và đèn nội thất ấm 2700K–3000K",
  "Ánh sáng đêm resort nghỉ dưỡng, đèn hắt gốc cây, đèn lối đi sân vườn và mặt nước hồ bơi phát sáng dịu",
  "Ánh sáng ngược chiều (Backlighting / Rim Light), viền sáng nổi bật hình khối công trình và tán cây",
  "Ánh sáng nắng chiều tà chiếu xuyên qua rèm voan mỏng vào không gian nội thất",
  "Ánh sáng giếng trời (Skylight) rọi thẳng xuống khoảng thông tầng và tiểu cảnh cây xanh trong nhà",
  "Ánh sáng nội thất tối giản kết hợp đèn hắt khe trần (cove lighting) và ánh sáng tự nhiên từ cửa kính lớn",
  "Ánh sáng nội thất buổi tối ấm cúng (Cozy Evening), đèn thả bàn ăn, đèn đọc sách 2700K, tương phản điện ảnh",
  "Ánh sáng nắng thu dịu nhẹ, tông màu ấm thanh lịch, bóng đổ kéo dài mềm mại",
  "Ánh sáng điện ảnh kịch tính (Dramatic Chiaroscuro), luồng nắng mạnh cắt xiên tạo mảng sáng tối sâu cho kiến trúc bê tông",
];

const FOREGROUND_PRESETS = [
  "Con đường nhựa sạch đẹp, vỉa hè lát đá gọn gàng, bó vỉa rõ nét",
  "Dòng sông êm đềm phản chiếu công trình và bầu trời",
  "Con suối nhỏ nước trong veo chảy qua những tảng đá cuội tự nhiên",
  "Sân trong kiến trúc lát đá tự nhiên, tiểu cảnh cây xanh và ánh nắng dịu",
  "Hồ bơi mặt nước xanh trong phẳng lặng kèm sàn gỗ thư giãn",
  "Vỉa hè đô thị lát đá cubic sạch sẽ, hàng cây bóng mát và cột đèn thanh mảnh",
  "Sân vườn lát đá bước dạo trên thảm cỏ xanh mướt và bụi cây nhiệt đới",
  "Hồ cá Koi trong veo với đá tảng tự nhiên, cây bonsai và cầu gỗ nhỏ",
  "Bãi cỏ xanh rộng cắt tỉa gọn gàng kết hợp lối đi sỏi trắng",
  "Đường dạo bộ ven hồ có lan can thanh mảnh và hàng cây rủ bóng",
  "Phố đi bộ lát gạch sạch đẹp với ghế nghỉ và bồn hoa trang trí",
  "Lối vào cổng đá tự nhiên, bậc tam cấp sắc nét và bồn cây xanh hai bên",
  "Sân gạch đỏ truyền thống Bắc Bộ sạch sẽ, thoáng đãng và chậu cây cảnh",
  "Mặt đường và sân đá ướt nhẹ sau mưa tạo hiệu ứng phản chiếu tinh tế",
  "Tán lá cây xanh mờ nhẹ ở góc tiền cảnh tạo khung chiều sâu nhiếp ảnh",
  "Quảng trường nhỏ lát đá granite, ghế ngồi kiến trúc và vài người đi bộ tự nhiên",
  "Mặt hồ sen / mặt nước tĩnh lặng tạo độ sâu phản chiếu mềm mại",
  "Khoảng sân trước rộng rãi với lối xe vào lát đá bazan sạch đẹp",
  "Vườn hoa nhiệt đới nhiều tầng tán xen kẽ đá cuội và đèn nấm sân vườn",
  "Bậc thềm dẫn lối bằng bê tông mài kết hợp dải đèn LED hắt chân nhẹ nhàng",
];

const BACKGROUND_PRESETS = [
  "Cụm nhà cao tầng và đường chân trời đô thị hiện đại mờ nhẹ theo chiều sâu",
  "Khu nhà thấp tầng đồng bộ mái ngói và mảng xanh yên bình",
  "Đồi núi chập trùng xanh thẫm ẩn hiện trong lớp sương mỏng tự nhiên",
  "Khu đô thị hiện đại quy hoạch đồng bộ, hạ tầng khang trang và nhiều cây xanh",
  "Rừng thông Đà Lạt bạt ngàn xanh mát trải dài phía sau công trình",
  "Đường chân trời thành phố hiện đại với các tòa tháp kính thanh lịch ở xa",
  "Cánh đồng lúa xanh bát ngát trải dài tới chân trời yên bình",
  "Mặt biển xanh thẳm và đường chân trời đại dương thoáng đãng",
  "Dãy nhà phố liền kề đồng bộ kiến trúc sạch đẹp, tỷ lệ hài hòa",
  "Công viên cây xanh đô thị rộng lớn với những tán cây cổ thụ cao vút",
  "Khu biệt thự cao cấp ẩn hiện sau những hàng cây xanh mát",
  "Dòng sông lớn uốn lượn và cây cầu dây văng hiện đại phía xa",
  "Vườn cây ăn trái xum xuê đặc trưng làng quê Việt Nam",
  "Triền đồi cỏ xanh thoai thoải hòa cùng bầu trời mây trắng bồng bềnh",
  "Khu phố cổ mái ngói âm dương rêu phong mang dấu ấn di sản",
  "Khu trung tâm thương mại và các tòa tháp văn phòng kính hiện đại",
  "Đồi chè xanh ngát xếp tầng mềm mại vùng trung du",
  "Dãy núi đá vôi hùng vĩ đặc trưng miền Bắc Việt Nam phía hậu cảnh",
  "Rừng dừa ven biển nhiệt đới đung đưa nhẹ trong gió",
  "Không gian bầu trời thoáng rộng tinh khiết, không có công trình cao che khuất",
];

const LANDSCAPE_TREE_PRESETS = [
  "Cây Bàng Đài Loan (Terminalia mantaly) tán tầng thanh thoát",
  "Cây Lộc Vừng (Barringtonia acutangula) dáng cổ thụ duyên dáng bên mặt nước",
  "Cây Sứ Đại / Hoa Đại trắng (Plumeria) thân uyển chuyển nhiệt đới",
  "Cây Chuông Vàng (Tabebuia argentea) nở hoa vàng rực rỡ cảnh quan đô thị",
  "Cây Kèn Hồng (Tabebuia rosea) tán hoa hồng phấn lãng mạn",
  "Cây Giáng Hương (Pterocarpus macrocarpus) bóng mát đô thị cao cấp",
  "Cây Sang (Sterculia lanceolata) tán tròn đều sang trọng sân vườn biệt thự",
  "Cây Chà Là Trung Đông (Phoenix dactylifera) phong cách resort villa cao cấp",
  "Cây Cọ Mỹ / Cọ Dầu (Washingtonia palm) tạo chiều cao nhiệt đới nghỉ dưỡng",
  "Cây Cau Vua (Roystonea regia) thân thẳng uy nghi dọc lối vào công trình",
  "Cây Cau Cảnh cụm (Dypsis lutescens) bụi xanh mềm mại che chắn nhẹ nhàng",
  "Cây Dừa Cảnh nhiệt đới (Cocos nucifera) ven hồ bơi và sân vườn resort",
  "Cây Chuối Rẻ Quạt (Ravenala madagascariensis) điểm nhấn kiến trúc Modern Tropical",
  "Cây Chuối Thiên Điểu (Strelitzia nicolai) lá bản lớn phong cách hiện đại tối giản",
  "Cây Trúc Quân Tử (Bambusa multiplex) hàng rào xanh thanh lịch Á Đông",
  "Cây Trúc Cần Câu / Tre Vàng (Phyllostachys aurea) sân vườn thiền và Indochine",
  "Cây Tùng La Hán (Podocarpus macrophyllus) dáng nghệ thuật cho biệt thự và vườn Nhật",
  "Cây Thông Đen Nhật Bản (Pinus thunbergii) bonsai cổ thụ sân vườn Zen",
  "Cây Thông Ba Lá Đà Lạt (Pinus kesiya) cao vút đặc trưng cảnh quan cao nguyên",
  "Cây Phong Lá Đỏ Nhật Bản (Acer palmatum) điểm nhấn sắc lá đỏ cam tinh tế",
  "Cây Ô Liu Địa Trung Hải (Olea europaea) thân cổ điển lá xanh bạc tối giản",
  "Cây Bàng Singapore (Ficus lyrata) lá to bóng đẹp cho sân trong và giếng trời",
  "Cây Đa Búp Đỏ (Ficus elastica) mảng lá xanh đậm hiện đại",
  "Cây Si Bonsai / Gừa cổ thụ (Ficus microcarpa) tán tạo hình nghệ thuật",
  "Cây Khế Cổ Thụ (Averrhoa carambola) mộc mạc cho sân vườn truyền thống Việt Nam",
  "Cây Vú Sữa (Chrysophyllum cainito) tán rộng rợp bóng sân nhà vườn",
  "Cây Xoài Cổ Thụ (Mangifera indica) tán sum suê xanh mát sân vườn",
  "Cây Me Tây / Muồng Tím (Samanea saman) tán dù rộng lớn cho công viên và resort",
  "Cây Phượng Vĩ (Delonix regia) hoa đỏ rực rỡ đặc trưng đô thị Việt Nam",
  "Cây Bằng Lăng Tím (Lagerstroemia speciosa) sắc tím dịu dọc tuyến phố",
  "Cây Hoa Ban Tây Bắc (Bauhinia variegata) hoa trắng tím thanh nhã",
  "Cây Móng Bò Tím (Bauhinia purpurea) tán lá nhẹ nhàng cho lối dạo sân vườn",
  "Cây Muồng Hoàng Yến / Osaka Vàng (Cassia fistula) chùm hoa vàng rủ lãng mạn",
  "Cây Lim Xẹt / Phượng Vàng (Peltophorum pterocarpum) bóng mát đường phố đô thị",
  "Cây Sao Đen (Hopea odorata) thân thẳng cao vút tạo trục cảnh quan",
  "Cây Dầu Rái (Dipterocarpus alatus) hàng cây đại lộ xanh mát",
  "Cây Sấu Hà Nội (Dracontomelon duperreanum) đặc trưng đường phố cổ Hà Nội",
  "Cây Hoa Sữa (Alstonia scholaris) tán tầng cổ điển không gian đô thị",
  "Cây Mộc Hương (Osmanthus fragrans) thanh tao cho sân vườn biệt thự Á Đông",
  "Cây Ngọc Lan Trắng (Magnolia champaca) tán cao gọn sang trọng",
  "Cây Nguyệt Quế (Murraya paniculata) bụi cắt tỉa gọn gàng và hàng rào xanh",
  "Cây Hoa Giấy rủ ban công (Bougainvillea) điểm nhấn sắc hoa rực rỡ mặt tiền",
  "Cây Cúc Tần Ấn Độ (Vernonia elliptica) rủ rèm xanh mềm mại trên mặt đứng",
  "Cây Thường Xuân / Thằn Lằn bám tường (Ficus pumila / Ivy) phủ xanh mảng tường bê tông",
  "Cây Dương Xỉ Cổ Đại / Dương Xỉ Nhiệt Đới (Tree Fern) tầng thấp vườn nhiệt đới ẩm",
  "Cây Trầu Bà Lá Xẻ (Monstera deliciosa) bồn cây nhiệt đới hiện đại",
  "Cây Ráy Voi (Alocasia macrorrhizos) lá bản lớn tạo lớp xanh nhiệt đới sâu",
  "Cây Bạch Trinh Biển / Thủy Trúc (Hymenocallis / Cyperus) viền hồ nước và tiểu cảnh",
  "Thảm Cỏ Nhung Nhật kết hợp Cỏ Đuôi Chồn (Zoysia & Pennisetum) nền cảnh quan mềm mại",
  "Cây Thùa & Xương Rồng Địa Trung Hải (Agave & Desert Succulents) vườn khô tối giản Wabi-Sabi",
];

const state = {
  aspect_ratio: "16:9",
  image_size: "2K",
  render_target: "flow",
  sync_target: "flow",
  sync_ratio: "16:9",
  sync_size: "2K",
  video_ratio: "16:9",
  video_duration: "8",
  video_target: "flow_app",
  slots: {
    input: null,
    style: null,
    site: null,
    mood: null,
    first: null,
    last: null,
    reviewRendered: null,
    reviewOriginal: null,
  },
  inputs: [],
  outputs: [],
  syncQueue: [],
  cameraQueue: [],
  selectedCameraFilters: new Set(),
  currentPreview: null,
  compareMode: false,
  skills: [],
  selectedSkills: new Set([
    "synchronized-multiview-arch-render",
    "arch-render-prompt-pro",
    "sketchup-flow-multiview-render",
  ]),
  smartPromptSelections: {
    "render-prompt": {
      style: null,
      context: null,
      lighting: null,
      foreground: null,
      background: null,
      landscape_tree: null,
      material: null,
    },
    "video-prompt": {
      video_motion: null,
    },
    "sync-material-lock": {
      sync_material: null,
    },
  },
  syncPreviewMode: "key",
  lastInputsSig: null,
  lastOutputsSig: null,
  lastJobsSig: null,
  hasRunningJobs: false,
  isPolling: false,
};

const TARGET_LABELS = {
  gemini_app: "Gemini Desktop App (UIA)",
  flow_app: "Google Flow Desktop (App)",
  flow: "Google Flow Web (Nano Banana)",
  chatgpt_app: "ChatGPT Desktop App",
  chatgpt: "ChatGPT Web (GPT Image)",
  gemini: "Gemini Web (Chrome CDP)",
};

function getTargetLabel(target) {
  return TARGET_LABELS[target] || "Gemini Web (Chrome CDP)";
}

function updateSyncTargetUI() {
  const label = getTargetLabel(state.sync_target);
  const badge = $("#sync-target-badge");
  if (badge) {
    badge.textContent = `target="${state.sync_target}" · ${label}`;
  }
  const syncBtn = $("#btn-run-sync");
  if (syncBtn) {
    syncBtn.textContent = `Chạy Render Đồng bộ trên ${label} (1-Click)`;
  }
  const autoReviewEl = $("#sync-auto-review");
  const autoReviewWrap = $("#sync-auto-review-wrap");
  if (autoReviewEl) {
    const isGeminiWeb = state.sync_target === "gemini";
    autoReviewEl.disabled = !isGeminiWeb;
    if (!isGeminiWeb) autoReviewEl.checked = false;
    if (autoReviewWrap) autoReviewWrap.style.opacity = isGeminiWeb ? "1" : "0.55";
  }
}

const SYNC_VIEW_ROLE_OPTIONS = [
  "Mặc định theo ảnh gốc (Preserve Original Camera Angle)",
  "Chính diện mặt tiền (Front Elevation)",
  "Góc 3/4 bên trái (Left 3/4 Perspective)",
  "Góc 3/4 bên phải (Right 3/4 Perspective)",
  "Góc sâu bên trái mặt tiền chính (Deep Left Oblique)",
  "Góc sâu bên phải mặt tiền chính (Deep Right Oblique)",
  "Góc thấp cận cảnh vật liệu & ban công (Low-Angle Detail)",
  "Góc chim bay toàn cảnh (Aerial Bird-Eye View)",
  "Góc nội thất rộng chủ đạo (Wide Main Interior)",
  "Góc đảo chiều không gian (Reverse Angle)",
];

const SYNC_PROMPT_PRESETS = {
  townhouse: {
    building_type:
      "Vietnamese modern townhouse / shophouse row with coplanar adjacent neighbor buildings",
    geometry_lock:
      "Strict 100% 3D geometry & coplanar massing lock — preserve exact floor count, proportions, rooflines, openings, and shared 3D vanishing points",
    lighting_lock:
      "Soft crisp 8:30 AM morning daylight, clean blue sky with light scattered clouds, consistent diagonal sunlight direction and soft architectural shadows",
    camera_style:
      "Full-frame DSLR architectural photography, 24mm tilt-shift lens, realistic glass reflections, authentic PBR materials, zero CGI plastic look",
    material_lock:
      "matte off-white architectural plaster, dark charcoal anodized aluminum window frames, low-iron clear glass, warm natural teak wood soffits, honed grey basalt stone base",
    context_map:
      "Left neighbor: 3-story clean modern white townhouse with glass balconies; Right neighbor: 2-story contemporary house with grey stone gate and decorative breeze blocks; Foreground: clean stone-paved sidewalk, neatly trimmed street trees, dry clean asphalt street",
  },
  villa: {
    building_type:
      "Contemporary luxury detached private villa with landscaped garden",
    geometry_lock:
      "Strict 100% 3D geometry & coplanar massing lock — preserve exact floor count, proportions, rooflines, openings, and shared 3D vanishing points",
    lighting_lock:
      "Warm Golden Hour late-afternoon sunlight, low diagonal amber rays highlighting material textures, warm 3000K interior glow",
    camera_style:
      "Architectural Digest editorial photography, refined color grading, balanced natural contrast",
    material_lock:
      "board-formed architectural concrete, natural teak timber slats, dark aluminum frames, low-iron clear glass",
    context_map:
      "Left side: lush tropical garden with frangipani trees and stone boundary wall; Right side: reflecting infinity pool, timber deck, ornamental lawn; Foreground: wide natural basalt driveway and manicured tropical shrubs",
  },
  interior: {
    building_type:
      "High-end architectural interior space across connected camera angles",
    geometry_lock:
      "Strict 100% 3D geometry & coplanar massing lock — preserve exact floor count, proportions, rooflines, openings, and shared 3D vanishing points",
    lighting_lock:
      "Natural daylight through large glass openings balanced with warm 3000K recessed interior cove lighting",
    camera_style:
      "Architectural Digest editorial photography, refined color grading, balanced natural contrast",
    material_lock:
      "natural warm oak veneer millwork, honed travertine marble flooring, matte off-white mineral plaster walls, brushed bronze hardware, neutral linen upholstery",
    context_map:
      "Consistent interior spatial layout: identical ceiling cove lines, flooring plank direction, curtain fabric, dining/living furniture placement, and exterior daylight view through windows across every camera angle",
  },
  resort: {
    building_type: "Tropical resort pavilion and hospitality complex",
    geometry_lock:
      "Strict 100% 3D geometry & coplanar massing lock — preserve exact floor count, proportions, rooflines, openings, and shared 3D vanishing points",
    lighting_lock:
      "Soft crisp 8:30 AM morning daylight, clean blue sky with light scattered clouds, consistent diagonal sunlight direction and soft architectural shadows",
    camera_style:
      "Full-frame DSLR architectural photography, 24mm tilt-shift lens, realistic glass reflections, authentic PBR materials, zero CGI plastic look",
    material_lock:
      "honed beige travertine stone, slim bronze anodized aluminum frames, warm textured plaster, clear glass",
    context_map:
      "Left side: tropical palm canopy and timber walkway; Right side: tranquil resort water feature and natural stone deck; Background: lush coastal greenery under consistent sky horizon",
  },
};

const SMART_PROMPT_CATEGORIES = {
  style: { targetId: "render-prompt", prefix: "", label: "phong cách" },
  context: {
    targetId: "render-prompt",
    prefix: "Bối cảnh: ",
    label: "bối cảnh",
    selectId: "context-select",
    presets: CONTEXT_PRESETS,
  },
  lighting: {
    targetId: "render-prompt",
    prefix: "Ánh sáng: ",
    label: "ánh sáng",
    selectId: "lighting-select",
    presets: LIGHTING_PRESETS,
  },
  foreground: {
    targetId: "render-prompt",
    prefix: "Tiền cảnh: ",
    label: "tiền cảnh",
    selectId: "foreground-select",
    presets: FOREGROUND_PRESETS,
  },
  background: {
    targetId: "render-prompt",
    prefix: "Hậu cảnh: ",
    label: "hậu cảnh",
    selectId: "background-select",
    presets: BACKGROUND_PRESETS,
  },
  landscape_tree: {
    targetId: "render-prompt",
    prefix: "Cây cảnh quan: ",
    label: "cây cảnh quan",
    selectId: "tree-select",
    presets: LANDSCAPE_TREE_PRESETS,
  },
  material: { targetId: "render-prompt", prefix: "", label: "vật liệu" },
  video_motion: { targetId: "video-prompt", prefix: "", label: "chuyển động" },
  sync_material: {
    targetId: "sync-material-lock",
    prefix: "",
    label: "vật liệu đồng bộ",
  },
};

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => Array.from(document.querySelectorAll(sel));

function showToast(msg) {
  const el = $("#toast");
  el.textContent = msg;
  el.classList.add("show");
  clearTimeout(el._timer);
  el._timer = setTimeout(() => el.classList.remove("show"), 3000);
}

async function api(path, options = {}) {
  const res = await fetch(path, options);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || `Lỗi HTTP ${res.status}`);
  }
  return data;
}

function renderSlot(elId, item, slotKey, placeholder) {
  const el = $(elId);
  if (!item) {
    el.className = "slot-value empty";
    el.innerHTML = placeholder;
    return;
  }
  el.className = "slot-value";
  el.innerHTML = `<span title="${item.path}">${item.name}</span><button class="mini-btn" data-clear="${slotKey}">Gỡ</button>`;
  el.querySelector("[data-clear]").onclick = () => {
    state.slots[slotKey] = null;
    refreshSlots();
  };
}

function refreshSlots() {
  renderSlot("#slot-input", state.slots.input, "input", 'Chưa chọn — bấm nút "Gốc" ở cột trái');
  renderSlot("#slot-style", state.slots.style, "style", "Chưa chọn — dùng để đồng bộ nhiều góc");
  renderSlot("#slot-site", state.slots.site, "site", "Chưa chọn — ghép khối hòa nhập hiện trạng & tỷ lệ lân cận");
  renderSlot("#slot-mood", state.slots.mood, "mood", "Chưa chọn — học hướng nắng, nhiệt độ màu & bầu khí quyển");
  renderSlot("#slot-first", state.slots.first, "first", 'Chưa chọn — bấm "Đầu" ở ảnh nguồn hoặc kết quả');
  renderSlot("#slot-last", state.slots.last, "last", "Chưa chọn — để trống nếu tạo từ 1 ảnh");
  renderSlot("#slot-review-rendered", state.slots.reviewRendered, "reviewRendered", 'Bấm "Duyệt" trên 1 ảnh ở cột Kết quả');
  renderSlot(
    "#slot-review-original",
    state.slots.reviewOriginal || state.slots.input,
    "reviewOriginal",
    "Tự dùng Ảnh góc gốc nếu đã chọn"
  );
}

function getArchConfig() {
  return {
    building_type: $("#arch-building-type")?.value || "",
    render_medium: $("#arch-render-medium")?.value || "",
    focal_length: $("#arch-focal-length")?.value || "",
    eye_level: $("#arch-eye-level")?.value || "",
    weather: $("#arch-weather")?.value || "",
    entourage: $("#arch-entourage")?.value || "",
    geometry_fidelity: $("#arch-fidelity")?.value || "",
    tilt_shift: $("#arch-tilt-shift")?.checked ?? true,
    negative_prompt: $("#arch-negative-prompt")?.value?.trim() || "",
  };
}

function renderBeforeAfterStage(beforeItem, afterItem) {
  const stage = $("#preview-stage");
  if (!stage || !beforeItem || !afterItem) return;
  stage.innerHTML = `
    <div class="compare-wrap">
      <img src="${afterItem.url}" alt="Sau render" />
      <div class="compare-before-clip" style="width:50%;">
        <img src="${beforeItem.url}" alt="Ảnh gốc" />
      </div>
      <span class="compare-tag left">TRƯỚC (GỐC)</span>
      <span class="compare-tag right">SAU (RENDER)</span>
      <input type="range" min="0" max="100" value="50" class="compare-slider" aria-label="Thanh trượt so sánh trước sau" />
    </div>
  `;
  const slider = stage.querySelector(".compare-slider");
  const clip = stage.querySelector(".compare-before-clip");
  if (slider && clip) {
    slider.oninput = () => {
      clip.style.width = `${slider.value}%`;
    };
  }
}

function setPreview(item) {
  const stage = $("#preview-stage");
  if (!item) return;
  state.currentPreview = item;
  if (state.compareMode && item.kind !== "video" && state.slots.input && state.slots.input.url !== item.url) {
    renderBeforeAfterStage(state.slots.input, item);
    return;
  }
  if (item.kind === "video") {
    stage.innerHTML = `<video src="${item.url}" controls autoplay muted loop></video>`;
  } else {
    stage.innerHTML = `<img src="${item.url}" alt="${item.name}" />`;
  }
}

function setPreviewText(text) {
  const stage = $("#preview-stage");
  stage.innerHTML = `<div class="preview-text"></div>`;
  stage.querySelector(".preview-text").textContent = text;
}

function renderMediaList(containerId, items, folder) {
  const box = $(containerId);
  box.innerHTML = "";
  if (!items.length) {
    box.innerHTML = `<div class="preview-placeholder" style="padding:12px;text-align:center">Chưa có tệp nào trong ${folder}/</div>`;
    return;
  }

  for (const item of items) {
    const card = document.createElement("div");
    card.className = "media-card";

    const thumbHtml =
      item.kind === "video"
        ? `<video class="media-thumb" src="${item.url}" muted></video>`
        : `<img class="media-thumb" src="${item.url}" alt="${item.name}" />`;

    const buttons =
      folder === "inputs"
        ? `
          <button class="mini-btn" data-act="input">Gốc</button>
          <button class="mini-btn" data-act="style">Mẫu</button>
          <button class="mini-btn" data-act="site">Hiện trạng</button>
          <button class="mini-btn" data-act="mood">Ánh sáng</button>
          <button class="mini-btn accent-mini" data-act="sync">+ Đa góc</button>
          <button class="mini-btn" data-act="first">Đầu</button>
          <button class="mini-btn" data-act="last">Cuối</button>
          <button class="mini-btn danger" data-act="del">Xóa</button>
        `
        : item.kind === "video"
        ? `
          <button class="mini-btn" data-act="preview">Xem</button>
          <button class="mini-btn danger" data-act="del">Xóa</button>
        `
        : `
          <button class="mini-btn" data-act="style">Mẫu</button>
          <button class="mini-btn" data-act="first">Đầu</button>
          <button class="mini-btn" data-act="last">Cuối</button>
          <button class="mini-btn" data-act="review">Duyệt</button>
          <button class="mini-btn accent-mini" data-act="clean-wm">Xóa WM</button>
          <button class="mini-btn danger" data-act="del">Xóa</button>
        `;

    card.innerHTML = `
      ${thumbHtml}
      <div class="media-meta">
        <div class="media-name" title="${item.path}">${item.name}</div>
        <div class="media-info">${item.size_kb} KB · ${item.modified.replace("T", " ")}</div>
        <div class="media-actions">${buttons}</div>
      </div>
    `;

    card.querySelector(".media-thumb").onclick = () => setPreview(item);
    card.querySelectorAll("[data-act]").forEach((btn) => {
      btn.onclick = async () => {
        const act = btn.dataset.act;
        if (act === "preview") return setPreview(item);
        if (act === "input") {
          state.slots.input = item;
          showToast(`Đã chọn ảnh gốc: ${item.name}`);
        } else if (act === "style") {
          state.slots.style = item;
          showToast(`Đã chọn mẫu vật liệu: ${item.name}`);
        } else if (act === "site") {
          state.slots.site = item;
          showToast(`Đã chọn ảnh Hiện trạng & Bối cảnh: ${item.name}`);
        } else if (act === "mood") {
          state.slots.mood = item;
          showToast(`Đã chọn ảnh Mood Ánh sáng: ${item.name}`);
        } else if (act === "sync") {
          if (!state.syncQueue.some((x) => x.path === item.path)) {
            const idx = state.syncQueue.length;
            state.syncQueue.push({
              ...item,
              viewLabel:
                SYNC_VIEW_ROLE_OPTIONS[Math.min(idx, SYNC_VIEW_ROLE_OPTIONS.length - 1)],
            });
            renderSyncQueue();
            showToast(`Đã thêm vào hàng đợi đồng bộ: ${item.name}`);
          } else {
            showToast(`${item.name} đã có trong hàng đợi đồng bộ.`);
          }
        } else if (act === "first") {
          state.slots.first = item;
          showToast(`Đã chọn Frame đầu Video: ${item.name}`);
        } else if (act === "last") {
          state.slots.last = item;
          showToast(`Đã chọn Frame cuối Video: ${item.name}`);
        } else if (act === "review") {
          state.slots.reviewRendered = item;
          switchTab("review");
          showToast(`Đã đưa vào mục thẩm định: ${item.name}`);
        } else if (act === "clean-wm") {
          try {
            const res = await api(`/api/clean-watermark/${encodeURIComponent(item.name)}`, {
              method: "POST",
            });
            showToast(`Đã xóa watermark cho ${item.name}`);
            setPreview({ ...item, url: res.url });
            await refreshFiles();
          } catch (err) {
            showToast(`Lỗi xóa watermark: ${err.message}`);
          }
        } else if (act === "del") {
          if (!confirm(`Xóa tệp ${item.name}?`)) return;
          await api(`/api/files/${folder}/${encodeURIComponent(item.name)}`, { method: "DELETE" });
          showToast(`Đã xóa ${item.name}`);
          await refreshAll();
        }
        refreshSlots();
      };
    });

    box.appendChild(card);
  }
}

async function refreshStatus() {
  try {
    const data = await api("/api/status");
    const chromePill = $("#pill-chrome");
    const chatgptPill = $("#pill-chatgpt");
    const geminiAppPill = $("#pill-gemini-app");
    const flowAppPill = $("#pill-flow-app");
    const chatgptAppPill = $("#pill-chatgpt-app");
    const suPill = $("#pill-sketchup");
    chromePill.className = `status-pill ${data.chrome_cdp.connected ? "online" : "offline"}`;
    if (chatgptPill) {
      const gptReady = Boolean(data.chrome_cdp.connected && data.chrome_cdp.chatgpt_tab_open);
      chatgptPill.className = `status-pill ${gptReady ? "online" : "offline"}`;
      chatgptPill.title = gptReady
        ? "Tab ChatGPT Web đang mở và sẵn sàng render"
        : "Chưa mở tab chatgpt.com trên Chrome CDP :9222 — bấm 'Mở ChatGPT Web'";
    }
    if (chatgptAppPill && data.chatgpt_desktop) {
      chatgptAppPill.className = `status-pill ${data.chatgpt_desktop.connected ? "online" : "offline"}`;
      chatgptAppPill.title = data.chatgpt_desktop.message || "ChatGPT Desktop App";
    }
    if (geminiAppPill && data.gemini_desktop) {
      geminiAppPill.className = `status-pill ${data.gemini_desktop.connected ? "online" : "offline"}`;
      geminiAppPill.title = data.gemini_desktop.message || "Gemini Desktop App";
    }
    if (flowAppPill && data.flow_desktop) {
      flowAppPill.className = `status-pill ${data.flow_desktop.connected ? "online" : "offline"}`;
      flowAppPill.title = data.flow_desktop.message || "Google Flow Desktop";
    }
    suPill.className = `status-pill ${data.sketchup.connected ? "online" : "offline"}`;
    if (data.session && data.session.name) {
      $("#session-name-label").textContent = `Phiên: ${data.session.name}`;
    }
  } catch (err) {
    console.error(err);
  }
}

function _buildFilesSig(files) {
  return JSON.stringify((files || []).map((f) => [f.name, f.size_kb, f.modified]));
}

async function refreshFiles() {
  const [ins, outs] = await Promise.all([
    api("/api/files?folder=inputs"),
    api("/api/files?folder=outputs"),
  ]);
  state.inputs = ins.files;
  state.outputs = outs.files;
  $("#inputs-count").textContent = ins.count;
  $("#outputs-count").textContent = outs.count;

  const inSig = _buildFilesSig(state.inputs);
  if (inSig !== state.lastInputsSig) {
    state.lastInputsSig = inSig;
    renderMediaList("#inputs-list", state.inputs, "inputs");
  }

  const outSig = _buildFilesSig(state.outputs);
  if (outSig !== state.lastOutputsSig) {
    state.lastOutputsSig = outSig;
    renderMediaList("#outputs-list", state.outputs, "outputs");
  }
}

async function refreshJobs() {
  const [jobsData, dispData] = await Promise.all([
    api("/api/jobs"),
    api("/api/antigravity/dispatches").catch(() => ({ dispatches: [] })),
  ]);
  const box = $("#jobs-list");
  const jobs = jobsData.jobs || [];
  const dispatches = dispData.dispatches || [];
  state.hasRunningJobs = jobs.some((j) => j.status === "running");

  const jobsSig = JSON.stringify({
    dispatches: dispatches.slice(0, 6).map((d) => [d.dispatch_id, d.status, d.updated_at, d.result?.summary]),
    jobs: jobs.map((j) => [j.id, j.status, j.progress, j.error, j.status === "running" ? j.elapsed_seconds : 0]),
  });
  if (jobsSig === state.lastJobsSig) {
    return;
  }
  state.lastJobsSig = jobsSig;

  if (!jobs.length && !dispatches.length) {
    box.innerHTML = `<div class="preview-placeholder">Chưa có tiến trình hoặc lệnh gửi Antigravity nào</div>`;
    return;
  }
  box.innerHTML = "";

  for (const d of dispatches.slice(0, 6)) {
    const item = document.createElement("div");
    item.className = "job-item";
    const stClass = d.status === "completed" ? "completed" : d.status === "failed" ? "failed" : "running";
    item.innerHTML = `
      <div class="job-top">
        <span>[Antigravity] ${d.action} · ${(d.target || "gemini").toUpperCase()}</span>
        <span class="job-status ${stClass}">${(d.status || "pending").toUpperCase()}</span>
      </div>
      <div class="job-progress">ID: ${d.dispatch_id} · ${d.created_at || ""}</div>
      ${d.result && d.result.summary ? `<div class="job-progress">${d.result.summary}</div>` : ""}
    `;
    box.appendChild(item);
  }

  for (const job of jobs) {
    const item = document.createElement("div");
    item.className = "job-item";
    item.innerHTML = `
      <div class="job-top">
        <span>${job.label}</span>
        <span class="job-status ${job.status}">${job.status.toUpperCase()} (${job.elapsed_seconds}s)</span>
      </div>
      ${job.progress && job.status === "running" ? `<div class="job-progress">${job.progress}</div>` : ""}
      ${job.error ? `<div class="job-err">${job.error}</div>` : ""}
    `;
    if (job.status === "completed" && typeof job.result === "string") {
      item.style.cursor = "pointer";
      item.onclick = () => setPreviewText(job.result);
    }
    box.appendChild(item);
  }
}

async function refreshAll() {
  await Promise.all([refreshStatus(), refreshFiles(), refreshJobs()]);
}

function switchTab(tabName) {
  $$(".tab").forEach((t) => t.classList.toggle("active", t.dataset.tab === tabName));
  $$(".tab-content").forEach((c) => c.classList.toggle("active", c.id === `tab-${tabName}`));
}

function copyAntigravityCommand(text) {
  $("#antigravity-cmd-box").textContent = text;
  navigator.clipboard.writeText(text).then(
    () => showToast("Đã sao chép lệnh chuẩn cho Google Antigravity!"),
    () => showToast("Đã tạo lệnh ở khung bên dưới (hãy copy thủ công).")
  );
}

async function uploadSingleForSlot(fileList, slotKey, label) {
  if (!fileList || !fileList.length) return;
  const form = new FormData();
  form.append("files", fileList[0]);
  try {
    const res = await api("/api/upload", { method: "POST", body: form });
    await refreshFiles();
    if (res.files && res.files.length) {
      state.slots[slotKey] = res.files[0];
      refreshSlots();
      showToast(`Đã tải & gắn ${label}: ${res.files[0].name}`);
    }
  } catch (err) {
    showToast(`Lỗi tải ảnh ${label}: ${err.message}`);
  }
}

function pruneDeletedInputReferences() {
  const validInputPaths = new Set(state.inputs.map((item) => item.path));
  for (const key of Object.keys(state.slots)) {
    const slotItem = state.slots[key];
    if (
      slotItem &&
      typeof slotItem.url === "string" &&
      slotItem.url.startsWith("/media/inputs/") &&
      !validInputPaths.has(slotItem.path)
    ) {
      state.slots[key] = null;
    }
  }
  state.syncQueue = state.syncQueue.filter(
    (item) =>
      !(typeof item.url === "string" && item.url.startsWith("/media/inputs/")) ||
      validInputPaths.has(item.path)
  );
  if (
    state.currentPreview &&
    typeof state.currentPreview.url === "string" &&
    state.currentPreview.url.startsWith("/media/inputs/") &&
    !validInputPaths.has(state.currentPreview.path)
  ) {
    state.currentPreview = state.inputs[0] || null;
    if (state.currentPreview) {
      setPreview(state.currentPreview);
    } else {
      $("#preview-stage").innerHTML =
        '<div class="preview-placeholder">Chọn một ảnh hoặc video để xem trước</div>';
    }
  }
}

async function uploadFiles(fileList) {
  if (!fileList || !fileList.length) return;
  const form = new FormData();
  for (const f of fileList) form.append("files", f);
  try {
    const res = await api("/api/upload?replace_existing=true", {
      method: "POST",
      body: form,
    });
    await refreshFiles();
    pruneDeletedInputReferences();
    if (state.inputs.length) {
      state.slots.input = state.inputs[0];
    }
    refreshSlots();
    renderSyncQueue();
    if (res.deleted_count > 0) {
      showToast(
        `Đã thay thế bằng ${res.count} ảnh nguồn mới (tự động xóa ${res.deleted_count} ảnh cũ)`
      );
    } else {
      showToast(`Đã tải lên ${res.count} ảnh vào inputs/`);
    }
  } catch (err) {
    showToast(`Lỗi tải ảnh: ${err.message}`);
  }
}

function escapeRegExp(str) {
  return str.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function formatSmartPromptSnippet(category, rawValue) {
  const cleaned = (rawValue || "").trim();
  if (!cleaned) return "";
  const cfg = SMART_PROMPT_CATEGORIES[category];
  if (!cfg) return cleaned;
  return cfg.prefix ? `${cfg.prefix}${cleaned}` : cleaned;
}

function normalizePromptText(text) {
  let out = (text || "").replace(/\s*,\s*/g, ", ");
  while (/,\s*,/.test(out)) {
    out = out.replace(/,\s*,+/g, ", ");
  }
  out = out.replace(/^[\s,;]+|[\s,;]+$/g, "");
  return out.replace(/[ \t]{2,}/g, " ");
}

function getCategoryCandidates(category) {
  const cfg = SMART_PROMPT_CATEGORIES[category];
  if (!cfg) return [];
  const rawSet = new Set();
  if (Array.isArray(cfg.presets)) {
    for (const p of cfg.presets) {
      if (p && p.trim()) rawSet.add(p.trim());
    }
  }
  $$(`.preset-chips[data-category="${category}"] .tag`).forEach((tag) => {
    const t = (tag.dataset.text || "").trim();
    if (t) rawSet.add(t);
  });

  const candidates = [];
  for (const raw of rawSet) {
    if (cfg.prefix) {
      candidates.push(`${cfg.prefix}${raw}`);
    }
    candidates.push(raw);
  }
  // Ưu tiên chuỗi dài hơn trước để tránh khớp nhầm chuỗi con
  candidates.sort((a, b) => b.length - a.length);
  return candidates;
}

function syncSmartPromptUI(category) {
  const cfg = SMART_PROMPT_CATEGORIES[category];
  if (!cfg) return;
  const selMap = state.smartPromptSelections[cfg.targetId] || {};
  const active = selMap[category] || null;
  const activeRaw = active ? active.raw : "";

  $$(`.preset-chips[data-category="${category}"] .tag`).forEach((tag) => {
    const isMatch = Boolean(activeRaw) && (tag.dataset.text || "").trim() === activeRaw;
    tag.classList.toggle("active", isMatch);
  });

  if (cfg.selectId) {
    const selectEl = document.getElementById(cfg.selectId);
    if (selectEl) {
      const hasOption = Array.from(selectEl.options).some((opt) => opt.value === activeRaw);
      selectEl.value = hasOption ? activeRaw : "";
    }
  }
}

function syncSmartPromptFromTextarea(targetId) {
  const promptEl = document.getElementById(targetId);
  if (!promptEl) return;
  const currentLower = promptEl.value.toLowerCase();
  const selMap = state.smartPromptSelections[targetId];
  if (!selMap) return;

  for (const [category, active] of Object.entries(selMap)) {
    if (!active) continue;
    const hasFormatted = active.formatted && currentLower.includes(active.formatted.toLowerCase());
    const hasRaw = active.raw && currentLower.includes(active.raw.toLowerCase());
    if (!hasFormatted && !hasRaw) {
      selMap[category] = null;
      syncSmartPromptUI(category);
    }
  }
}

function applySmartPromptOption(category, rawValue, { toggleOffIfSame = false, notify = false } = {}) {
  const cfg = SMART_PROMPT_CATEGORIES[category];
  if (!cfg) return;
  const promptEl = document.getElementById(cfg.targetId);
  if (!promptEl) return;

  const selMap = state.smartPromptSelections[cfg.targetId];
  const prev = selMap[category];
  const nextRaw = (rawValue || "").trim();

  // Bấm lại đúng tùy chọn đang bật -> gỡ khỏi prompt
  const isRemoving = !nextRaw || (toggleOffIfSame && prev && prev.raw === nextRaw);
  const newSnippet = isRemoving ? "" : formatSmartPromptSnippet(category, nextRaw);

  let text = promptEl.value || "";
  let replacedInPlace = false;

  // 1. Ưu tiên tìm đúng tùy chọn cũ đã chọn trước đó trong cùng nhóm
  const prevCandidates = [];
  if (prev) {
    if (prev.formatted) prevCandidates.push(prev.formatted);
    if (prev.raw && prev.raw !== prev.formatted) prevCandidates.push(prev.raw);
  }
  const allCandidates = [...prevCandidates, ...getCategoryCandidates(category)];
  const seen = new Set();
  const PLACEHOLDER = "__SMART_PROMPT_SLOT_PLACEHOLDER__";

  for (const cand of allCandidates) {
    const key = cand.toLowerCase();
    if (!cand || seen.has(key)) continue;
    seen.add(key);

    const re = new RegExp(escapeRegExp(cand), "gi");
    if (re.test(text)) {
      if (!replacedInPlace) {
        let firstDone = false;
        text = text.replace(re, () => {
          if (!firstDone) {
            firstDone = true;
            return PLACEHOLDER;
          }
          return "";
        });
        replacedInPlace = true;
      } else {
        // Loại bỏ bất kỳ tùy chọn cũ dư thừa nào khác thuộc cùng danh sách bộ lọc
        text = text.replace(re, "");
      }
    }
  }

  if (replacedInPlace) {
    text = text.replace(PLACEHOLDER, () => newSnippet);
    text = normalizePromptText(text);
  } else if (newSnippet) {
    const trimmed = normalizePromptText(text);
    text = trimmed ? `${trimmed}, ${newSnippet}` : newSnippet;
  } else {
    text = normalizePromptText(text);
  }

  promptEl.value = text;
  selMap[category] = isRemoving ? null : { raw: nextRaw, formatted: newSnippet };
  syncSmartPromptUI(category);
  if (cfg.targetId === "sync-material-lock" || cfg.targetId === "render-prompt") {
    updateSyncCompiledPreview();
  }

  if (notify) {
    if (isRemoving) {
      showToast(`Đã gỡ ${cfg.label} khỏi Prompt`);
    } else if (prev && prev.raw !== nextRaw) {
      showToast(`Đã cập nhật ${cfg.label} mới vào Prompt (thay thế lựa chọn cũ)`);
    } else {
      showToast(`Đã tích hợp ${cfg.label} vào Prompt`);
    }
  }
}

function initContextPresets() {
  const sel = $("#context-select");
  if (!sel) return;
  CONTEXT_PRESETS.forEach((text, idx) => {
    const opt = document.createElement("option");
    opt.value = text;
    opt.textContent = `${idx + 1}. ${text}`;
    sel.appendChild(opt);
  });

  const applySelected = () => {
    const val = sel.value.trim();
    applySmartPromptOption("context", val, { toggleOffIfSame: false, notify: true });
  };

  sel.onchange = applySelected;
  $("#btn-insert-context").onclick = () => {
    if (!sel.value.trim()) {
      return showToast("Hãy chọn 1 bối cảnh trong danh sách trước.");
    }
    applySelected();
  };
}

function initLightingPresets() {
  const sel = $("#lighting-select");
  if (!sel) return;
  LIGHTING_PRESETS.forEach((text, idx) => {
    const opt = document.createElement("option");
    opt.value = text;
    opt.textContent = `${idx + 1}. ${text}`;
    sel.appendChild(opt);
  });

  const applySelected = () => {
    const val = sel.value.trim();
    applySmartPromptOption("lighting", val, { toggleOffIfSame: false, notify: true });
  };

  sel.onchange = applySelected;
  $("#btn-insert-lighting").onclick = () => {
    if (!sel.value.trim()) {
      return showToast("Hãy chọn 1 kịch bản ánh sáng trong danh sách trước.");
    }
    applySelected();
  };
}

function initForegroundPresets() {
  const sel = $("#foreground-select");
  if (!sel) return;
  FOREGROUND_PRESETS.forEach((text, idx) => {
    const opt = document.createElement("option");
    opt.value = text;
    opt.textContent = `${idx + 1}. ${text}`;
    sel.appendChild(opt);
  });

  const applySelected = () => {
    const val = sel.value.trim();
    applySmartPromptOption("foreground", val, { toggleOffIfSame: false, notify: true });
  };

  sel.onchange = applySelected;
  $("#btn-insert-foreground").onclick = () => {
    if (!sel.value.trim()) {
      return showToast("Hãy chọn 1 yếu tố tiền cảnh trong danh sách trước.");
    }
    applySelected();
  };
}

function initBackgroundPresets() {
  const sel = $("#background-select");
  if (!sel) return;
  BACKGROUND_PRESETS.forEach((text, idx) => {
    const opt = document.createElement("option");
    opt.value = text;
    opt.textContent = `${idx + 1}. ${text}`;
    sel.appendChild(opt);
  });

  const applySelected = () => {
    const val = sel.value.trim();
    applySmartPromptOption("background", val, { toggleOffIfSame: false, notify: true });
  };

  sel.onchange = applySelected;
  $("#btn-insert-background").onclick = () => {
    if (!sel.value.trim()) {
      return showToast("Hãy chọn 1 yếu tố hậu cảnh trong danh sách trước.");
    }
    applySelected();
  };
}

function initLandscapeTreePresets() {
  const sel = $("#tree-select");
  if (!sel) return;
  LANDSCAPE_TREE_PRESETS.forEach((text, idx) => {
    const opt = document.createElement("option");
    opt.value = text;
    opt.textContent = `${idx + 1}. ${text}`;
    sel.appendChild(opt);
  });

  const applySelected = () => {
    const val = sel.value.trim();
    applySmartPromptOption("landscape_tree", val, { toggleOffIfSame: false, notify: true });
  };

  sel.onchange = applySelected;
  $("#btn-insert-tree").onclick = () => {
    if (!sel.value.trim()) {
      return showToast("Hãy chọn 1 loại cây cảnh quan trong danh sách trước.");
    }
    applySelected();
  };
}

function getSyncPromptConfig() {
  return {
    building_type: $("#sync-building-type")?.value || "",
    geometry_lock: $("#sync-geometry-lock")?.value || "",
    lighting_lock: $("#sync-lighting-lock")?.value || "",
    camera_style: $("#sync-camera-style")?.value || "",
    material_lock: $("#sync-material-lock")?.value?.trim() || "",
    context_map: $("#sync-context-map")?.value?.trim() || "",
    tilt_shift: $("#sync-lock-tiltshift")?.checked ?? true,
    brand_new_clean: $("#sync-lock-brandnew")?.checked ?? true,
    strict_dual_ref_lock: $("#sync-lock-dualref")?.checked ?? true,
    no_watermark: $("#sync-lock-nowm")?.checked ?? true,
  };
}

function compileSyncPromptClient({ isKeyView = true, viewLabel = "" } = {}) {
  const cfg = getSyncPromptConfig();
  const userNotes =
    $("#sync-prompt")?.value?.trim() ||
    $("#render-prompt")?.value?.trim() ||
    "";
  const cleanLabel = (viewLabel || "").trim();

  const refRoles = {
    image_1: {
      role: "PRIMARY_CANVAS_AND_CAMERA_BLUEPRINT",
      instruction:
        "Image 1 is the 3D SketchUp/source blueprint. Paint photorealistic architectural surfaces directly over Image 1's exact camera viewpoint, building rotation, visible facade sides, silhouette, floor count, window/door openings, and 3D vanishing lines pixel-for-pixel.",
    },
  };
  if (!isKeyView) {
    refRoles.image_2 = {
      role: "MATERIAL_LIGHTING_AND_CONTEXT_SWATCH_ONLY",
      instruction:
        "Image 2 is the Key View reference for material, lighting, and context synchronization ONLY. Sample the exact facade materials, colors, railing finish, sunlight direction, sky palette, and matching urban neighborhood style from Image 2, and project them freshly onto the exact 3D geometry and camera perspective of Image 1.",
    };
  }

  const payload = {
    task: "ARCHITECTURAL_MULTIVIEW_PHOTOREALISTIC_RENDER",
    view_role: isKeyView ? "KEY_VIEW" : "SYNCHRONIZED_ANGLE_VIEW",
    output_format: {
      aspect_ratio: state.sync_ratio || "16:9",
      quality: state.sync_size || "2K",
      framing: "Full-bleed edge-to-edge unobstructed architectural photograph",
    },
    camera_specification: {
      camera_mode: "PRESERVE_SOURCE_CAMERA",
      requested_label: cleanLabel || "Mặc định theo ảnh gốc",
      vertical_correction: cfg.tilt_shift
        ? "Strict 2-point architectural tilt-shift (all vertical edges strictly parallel and plumb)"
        : "Natural perspective",
    },
    reference_images_roles: refRoles,
    architectural_consistency_lock: {
      building_geometry_and_massing: cfg.geometry_lock || "100% strict 3D geometry lock",
      materials_and_color_palette: cfg.material_lock || "100% identical exterior materials and colors across all views",
      environment_and_site_context: cfg.context_map || "100% consistent left-to-right site context across all views",
      lighting_and_sky_atmosphere: cfg.lighting_lock || "100% consistent sun angle and sky mood across all views",
    },
    architectural_config: {
      ...(cfg.building_type ? { building_typology: cfg.building_type } : {}),
      ...(cfg.camera_style ? { photography_style: cfg.camera_style } : {}),
      ...(cfg.brand_new_clean
        ? {
            surface_condition:
              "Brand-new freshly completed construction, crisp clean edges, authentic PBR micro-textures, zero CGI plastic look",
          }
        : {}),
    },
    ...(userNotes ? { design_specification: userNotes } : {}),
    negative_constraints: [
      "No watermarks, no text, no logos, no borders, no split-screen collages",
      "Do NOT alter floor count, window/door shapes, facade proportions, or architectural style",
      "Do NOT change materials, colors, lighting mood, or surrounding neighborhood context between angles",
    ],
  };

  return JSON.stringify(payload, null, 2);
}

function updateSyncCompiledPreview() {
  const pre = $("#sync-compiled-preview");
  if (!pre) return;
  const isKey = state.syncPreviewMode !== "followup";
  const sampleLabel = isKey
    ? state.syncQueue[0]?.viewLabel || SYNC_VIEW_ROLE_OPTIONS[0]
    : state.syncQueue[1]?.viewLabel || SYNC_VIEW_ROLE_OPTIONS[1];
  pre.textContent = compileSyncPromptClient({ isKeyView: isKey, viewLabel: sampleLabel });
}

function applySyncPromptPreset(presetKey) {
  const preset = SYNC_PROMPT_PRESETS[presetKey];
  if (!preset) return;
  if ($("#sync-building-type")) $("#sync-building-type").value = preset.building_type;
  if ($("#sync-geometry-lock")) $("#sync-geometry-lock").value = preset.geometry_lock;
  if ($("#sync-lighting-lock")) $("#sync-lighting-lock").value = preset.lighting_lock;
  if ($("#sync-camera-style")) $("#sync-camera-style").value = preset.camera_style;
  if ($("#sync-material-lock")) $("#sync-material-lock").value = preset.material_lock;
  if ($("#sync-context-map")) $("#sync-context-map").value = preset.context_map;

  $$("#sync-preset-buttons .tag").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.syncPreset === presetKey);
  });
  state.smartPromptSelections["sync-material-lock"].sync_material = null;
  syncSmartPromptUI("sync_material");
  updateSyncCompiledPreview();
}

function renderSyncQueue() {
  const box = $("#sync-queue-list");
  if (!box) return;
  if (!state.syncQueue.length) {
    box.innerHTML = `<div class="preview-placeholder">Chưa có ảnh nào — bấm "+ Đa góc" trên ảnh ở cột trái hoặc bấm "+ Tất cả inputs/"</div>`;
    updateSyncCompiledPreview();
    return;
  }
  box.innerHTML = "";
  state.syncQueue.forEach((item, idx) => {
    if (!item.viewLabel) {
      item.viewLabel =
        SYNC_VIEW_ROLE_OPTIONS[Math.min(idx, SYNC_VIEW_ROLE_OPTIONS.length - 1)];
    }
    const row = document.createElement("div");
    row.className = "sync-queue-item";
    const roleLabel = idx === 0 ? "Góc #1 · KEY VIEW" : `Góc #${idx + 1} · Đồng bộ`;
    const roleOptionsHtml = SYNC_VIEW_ROLE_OPTIONS.map(
      (opt) =>
        `<option value="${opt}" ${item.viewLabel === opt ? "selected" : ""}>${opt}</option>`
    ).join("");
    row.innerHTML = `
      <span class="sync-queue-item-left" title="${item.path}">
        <span class="role-badge">${roleLabel}</span>
        <span class="sync-queue-name">${item.name}</span>
      </span>
      <select class="studio-select sync-view-role-select" data-role-idx="${idx}" title="Vai trò góc camera">
        ${roleOptionsHtml}
      </select>
      <div style="display:flex;gap:4px;flex-shrink:0;">
        ${idx > 0 ? `<button type="button" class="mini-btn" data-up="${idx}">↑</button>` : ""}
        <button type="button" class="mini-btn danger" data-rm="${idx}">Gỡ</button>
      </div>
    `;
    const roleSel = row.querySelector("[data-role-idx]");
    if (roleSel) {
      roleSel.onchange = () => {
        item.viewLabel = roleSel.value;
        updateSyncCompiledPreview();
      };
    }
    const upBtn = row.querySelector("[data-up]");
    if (upBtn) {
      upBtn.onclick = () => {
        const tmp = state.syncQueue[idx - 1];
        state.syncQueue[idx - 1] = state.syncQueue[idx];
        state.syncQueue[idx] = tmp;
        renderSyncQueue();
      };
    }
    row.querySelector("[data-rm]").onclick = () => {
      state.syncQueue.splice(idx, 1);
      renderSyncQueue();
    };
    box.appendChild(row);
  });
  updateSyncCompiledPreview();
}

async function loadSkills() {
  try {
    const data = await api("/api/skills");
    state.skills = data.skills || [];
    $("#skills-count").textContent = `${state.skills.length} skills`;
    renderSkillsGrid();
  } catch (err) {
    console.error("Không tải được skills:", err);
  }
}

function renderSkillsGrid() {
  const grid = $("#skills-grid");
  if (!grid) return;
  grid.innerHTML = "";
  for (const sk of state.skills) {
    const checked = state.selectedSkills.has(sk.id);
    const card = document.createElement("div");
    card.className = `skill-card ${checked ? "active" : ""}`;
    card.innerHTML = `
      <div class="skill-card-top">
        <label>
          <input type="checkbox" ${checked ? "checked" : ""} />
          <span>${sk.id}</span>
        </label>
        <button type="button" class="mini-btn" data-view="${sk.id}">Xem</button>
      </div>
      <div class="skill-card-desc">${sk.description}</div>
    `;
    card.querySelector("input").onchange = (e) => {
      if (e.target.checked) state.selectedSkills.add(sk.id);
      else state.selectedSkills.delete(sk.id);
      card.classList.toggle("active", e.target.checked);
    };
    card.querySelector("[data-view]").onclick = () => {
      $("#skill-modal-title").textContent = `${sk.id} (${sk.line_count} dòng)`;
      $("#skill-modal-body").textContent = sk.content;
      $("#skill-modal").classList.remove("hidden");
    };
    grid.appendChild(card);
  }
}

function initSyncEvents() {
  $$("#sync-preset-buttons .tag").forEach((btn) => {
    btn.onclick = () => {
      applySyncPromptPreset(btn.dataset.syncPreset);
      showToast(`Đã áp dụng kịch bản mẫu: ${btn.textContent.trim()}`);
    };
  });

  [
    "#sync-building-type",
    "#sync-geometry-lock",
    "#sync-lighting-lock",
    "#sync-camera-style",
    "#sync-material-lock",
    "#sync-context-map",
    "#sync-lock-tiltshift",
    "#sync-lock-brandnew",
    "#sync-lock-dualref",
    "#sync-lock-nowm",
    "#sync-prompt",
  ].forEach((sel) => {
    const el = $(sel);
    if (!el) return;
    el.addEventListener("change", updateSyncCompiledPreview);
    el.addEventListener("input", updateSyncCompiledPreview);
  });

  $$("[data-sync-preview-tab]").forEach((btn) => {
    btn.onclick = () => {
      state.syncPreviewMode = btn.dataset.syncPreviewTab;
      $$("[data-sync-preview-tab]").forEach((b) =>
        b.classList.toggle("accent-mini", b.dataset.syncPreviewTab === state.syncPreviewMode)
      );
      updateSyncCompiledPreview();
    };
  });

  const btnCopyCompiled = $("#btn-copy-compiled-sync");
  if (btnCopyCompiled) {
    btnCopyCompiled.onclick = () => {
      const text = $("#sync-compiled-preview")?.textContent?.trim();
      if (!text) return;
      navigator.clipboard.writeText(text).then(
        () => showToast("Đã sao chép Prompt chuẩn đồng bộ!"),
        () => showToast("Không thể truy cập clipboard.")
      );
    };
  }

  $("#btn-sync-add-all").onclick = () => {
    const imgs = state.inputs
      .filter((f) => f.kind === "image")
      .map((f, idx) => ({
        ...f,
        viewLabel: SYNC_VIEW_ROLE_OPTIONS[Math.min(idx, SYNC_VIEW_ROLE_OPTIONS.length - 1)],
      }));
    state.syncQueue = imgs;
    renderSyncQueue();
    showToast(`Đã thêm ${imgs.length} ảnh vào hàng đợi đồng bộ`);
  };

  $("#btn-sync-clear").onclick = () => {
    state.syncQueue = [];
    renderSyncQueue();
  };

  $("#skill-modal-close").onclick = () => $("#skill-modal").classList.add("hidden");
  $("#skill-modal").onclick = (e) => {
    if (e.target.id === "skill-modal") $("#skill-modal").classList.add("hidden");
  };

  $("#btn-run-sync").onclick = async () => {
    if (!state.syncQueue.length) {
      return showToast('Hãy thêm ít nhất 1 ảnh vào hàng đợi (bấm "+ Đa góc" hoặc "+ Thêm tất cả inputs/").');
    }
    const prompt =
      $("#sync-prompt").value.trim() ||
      $("#render-prompt").value.trim() ||
      "Photorealistic architectural visualization, crisp daylight, physically accurate PBR materials";
    const syncPromptConfig = getSyncPromptConfig();
    const viewLabels = state.syncQueue.map((x) => x.viewLabel || "");
    try {
      await api("/api/pipeline/sync-multiview", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          image_paths: state.syncQueue.map((x) => x.path),
          prompt,
          aspect_ratio: state.sync_ratio,
          image_size: state.sync_size,
          target: state.sync_target,
          auto_review: $("#sync-auto-review").checked,
          max_retries: Number($("#sync-max-retries").value),
          selected_skills: Array.from(state.selectedSkills),
          site_context_reference_path: state.slots.site?.path || null,
          lighting_mood_reference_path: state.slots.mood?.path || null,
          remove_watermark: syncPromptConfig.no_watermark,
          output_prefix: $("#sync-prefix").value.trim() || "sync_view",
          sync_prompt_config: syncPromptConfig,
          view_labels: viewLabels,
        }),
      });
      showToast(
        `Đã khởi chạy Render Đồng bộ trên ${getTargetLabel(state.sync_target)} (${state.syncQueue.length} góc · ${state.sync_ratio} · ${state.sync_size})!`
      );
      refreshJobs();
    } catch (err) {
      showToast(`Lỗi: ${err.message}`);
    }
  };

  $("#btn-copy-sync-cmd").onclick = () => {
    const keyPrompt = compileSyncPromptClient({
      isKeyView: true,
      viewLabel: state.syncQueue[0]?.viewLabel || SYNC_VIEW_ROLE_OPTIONS[0],
    });
    const followupPrompt = compileSyncPromptClient({
      isKeyView: false,
      viewLabel: state.syncQueue[1]?.viewLabel || SYNC_VIEW_ROLE_OPTIONS[1],
    });
    const skills = Array.from(state.selectedSkills);
    const lines = [
      `Hãy áp dụng các Skills trong .agents/skills/ (${skills.join(", ") || "synchronized-multiview-arch-render"}) để chạy quy trình Render Đồng bộ Đa góc chuẩn 4 Trụ cột qua MCP 'gemini-arch-studio':`,
      `- Mô hình / Kênh chạy cụ thể: ${getTargetLabel(state.sync_target)} (target="${state.sync_target}"), aspect_ratio="${state.sync_ratio}", image_size="${state.sync_size}"`,
      `- Tự thẩm định Góc 1 (PASS/RETRY): ${$("#sync-auto-review").checked ? "BẬT" : "TẮT"} (tối đa ${$("#sync-max-retries").value} lượt thử lại)`,
      ...(state.slots.site ? [`- Ảnh tham chiếu Hiện trạng & Bối cảnh: "${state.slots.site.path}" (tuân thủ lộ giới, không lấn vỉa hè, hài hòa tuyến phố & tỷ lệ công trình lân cận)`] : []),
      ...(state.slots.mood ? [`- Ảnh tham chiếu Mood Ánh sáng: "${state.slots.mood.path}"`] : []),
      `- Prompt chuẩn Góc #1 (Key View): "${keyPrompt}"`,
      `- Prompt chuẩn Góc #2..N (Dual-Reference Sync): "${followupPrompt}"`,
      `- Danh sách góc máy theo thứ tự:`,
      ...(state.syncQueue.length
        ? state.syncQueue.map(
            (item, i) =>
              `  ${i + 1}. ${i === 0 ? "[KEY VIEW] " : "[ĐỒNG BỘ THEO GÓC 1] "}${item.viewLabel ? `(${item.viewLabel}) ` : ""}"${item.path}"`
          )
        : [`  1. [KEY VIEW] "<chon_anh_goc_1>"`]),
      `Yêu cầu: Render Góc 1 đạt chuẩn PASS rồi dùng chính ảnh Góc 1 làm style_reference_path cho toàn bộ các góc còn lại để đồng bộ 100% hình khối, vật liệu, bao cảnh trái-phải và ánh sáng.`,
    ];
    copyAntigravityCommand(lines.join("\n"));
  };

  updateSyncCompiledPreview();
}

function resetUiWorkspaceState() {
  state.slots = {
    input: null,
    style: null,
    site: null,
    mood: null,
    first: null,
    last: null,
    reviewRendered: null,
    reviewOriginal: null,
  };
  state.syncQueue = [];
  state.cameraQueue = [];
  state.selectedCameraFilters.clear();
  $$("#camera-filter-chips .cam-chip").forEach((c) => c.classList.remove("active"));
  state.compareMode = false;
  if ($("#btn-toggle-compare")) $("#btn-toggle-compare").classList.remove("accent-mini");
  state.currentPreview = null;
  state.lastInputsSig = null;
  state.lastOutputsSig = null;
  state.lastJobsSig = null;
  $("#render-prompt").value = "";
  $("#render-filename").value = "";
  $("#sync-prompt").value = "";
  $("#video-prompt").value = "";
  $("#video-filename").value = "";
  $("#context-select").value = "";
  $("#lighting-select").value = "";
  if ($("#foreground-select")) $("#foreground-select").value = "";
  if ($("#background-select")) $("#background-select").value = "";
  if ($("#tree-select")) $("#tree-select").value = "";
  for (const [category, cfg] of Object.entries(SMART_PROMPT_CATEGORIES)) {
    if (state.smartPromptSelections[cfg.targetId]) {
      state.smartPromptSelections[cfg.targetId][category] = null;
    }
    syncSmartPromptUI(category);
  }
  $("#antigravity-cmd-box").textContent =
    'Chọn ảnh và thông số ở trên rồi bấm "Copy lệnh cho Antigravity" để sinh lệnh điều phối tự chủ.';
  $("#preview-stage").innerHTML =
    '<div class="preview-placeholder">Chọn một ảnh/video kết quả để xem trước</div>';
  refreshSlots();
  renderCameraQueue();
  renderSyncQueue();
}

function initSessionEvents() {
  const modal = $("#session-modal");
  const closeModal = () => modal.classList.add("hidden");

  $("#btn-new-session").onclick = () => {
    $("#new-session-name").value = "";
    modal.classList.remove("hidden");
    $("#new-session-name").focus();
  };
  $("#session-modal-close").onclick = closeModal;
  $("#session-modal-cancel").onclick = closeModal;
  modal.onclick = (e) => {
    if (e.target.id === "session-modal") closeModal();
  };

  $("#session-modal-confirm").onclick = async () => {
    const btn = $("#session-modal-confirm");
    btn.disabled = true;
    btn.textContent = "Đang tạo phiên mới...";
    try {
      const res = await api("/api/session/reset", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_name: $("#new-session-name").value.trim() || null,
          archive_existing: $("#opt-archive-session").checked,
          clear_inputs: $("#opt-clear-inputs").checked,
          clear_outputs: $("#opt-clear-outputs").checked,
          clear_jobs: true,
          reset_gemini_chat: $("#opt-reset-gemini").checked,
        }),
      });
      resetUiWorkspaceState();
      closeModal();
      await refreshAll();
      const archiveNote = res.archived_to ? " (đã lưu trữ phiên cũ vào sessions/)" : "";
      showToast(`Đã tạo phiên mới: ${res.session.name}${archiveNote}`);
    } catch (err) {
      showToast(`Lỗi reset phiên: ${err.message}`);
    } finally {
      btn.disabled = false;
      btn.textContent = "Xác nhận tạo phiên mới";
    }
  };
}

async function sendDispatchToAntigravity(payload) {
  try {
    const res = await api("/api/antigravity/dispatch", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    $("#antigravity-cmd-box").textContent = res.trigger_command;
    await navigator.clipboard.writeText(res.trigger_command).catch(() => {});
    showToast(`Đã gửi gói ảnh & lệnh (${res.dispatch.dispatch_id})! Dán Ctrl+V vào Antigravity để chạy.`);
    refreshJobs();
  } catch (err) {
    showToast(`Lỗi gửi sang Antigravity: ${err.message}`);
  }
}

function initAntigravityDispatchButtons() {
  $("#btn-send-render-agy").onclick = () => {
    const prompt = $("#render-prompt").value.trim() || "Photorealistic architectural visualization";
    sendDispatchToAntigravity({
      action: "render",
      target: state.render_target,
      prompt,
      aspect_ratio: state.aspect_ratio,
      image_size: state.image_size,
      remove_watermark: $("#render-remove-wm")?.checked ?? true,
      output_filename: $("#render-filename").value.trim() || null,
      input_image_path: state.slots.input?.path || null,
      style_reference_path: state.slots.style?.path || null,
      site_context_reference_path: state.slots.site?.path || null,
      lighting_mood_reference_path: state.slots.mood?.path || null,
      selected_skills: Array.from(state.selectedSkills),
    });
  };

  $("#btn-send-sync-agy").onclick = () => {
    if (!state.syncQueue.length) {
      return showToast('Hãy thêm ít nhất 1 ảnh vào hàng đợi đồng bộ trước khi gửi.');
    }
    const prompt =
      $("#sync-prompt").value.trim() ||
      $("#render-prompt").value.trim() ||
      "Photorealistic architectural visualization";
    const syncPromptConfig = getSyncPromptConfig();
    sendDispatchToAntigravity({
      action: "sync_multiview",
      target: state.sync_target,
      prompt,
      aspect_ratio: state.sync_ratio,
      image_size: state.sync_size,
      remove_watermark: syncPromptConfig.no_watermark,
      auto_review: $("#sync-auto-review").checked,
      max_retries: Number($("#sync-max-retries").value),
      output_prefix: $("#sync-prefix").value.trim() || "sync_view",
      image_paths: state.syncQueue.map((x) => x.path),
      view_labels: state.syncQueue.map((x) => x.viewLabel || ""),
      sync_prompt_config: syncPromptConfig,
      site_context_reference_path: state.slots.site?.path || null,
      lighting_mood_reference_path: state.slots.mood?.path || null,
      selected_skills: Array.from(state.selectedSkills),
    });
  };

  $("#btn-send-video-agy").onclick = () => {
    if (!state.slots.first) {
      return showToast("Vui lòng chọn Khung hình đầu (First Frame) trước khi gửi.");
    }
    const prompt = $("#video-prompt").value.trim() || "Smooth cinematic architectural camera motion";
    sendDispatchToAntigravity({
      action: "video",
      target: state.video_target,
      prompt,
      aspect_ratio: state.video_ratio,
      duration_seconds: Number(state.video_duration),
      output_filename: $("#video-filename").value.trim() || null,
      first_frame_path: state.slots.first.path,
      last_frame_path: state.slots.last?.path || null,
      selected_skills: Array.from(state.selectedSkills),
    });
  };

  $("#btn-send-review-agy").onclick = () => {
    if (!state.slots.reviewRendered) {
      return showToast('Vui lòng bấm "Duyệt" trên 1 ảnh kết quả trước khi gửi.');
    }
    sendDispatchToAntigravity({
      action: "review",
      target: "gemini",
      rendered_image_path: state.slots.reviewRendered.path,
      original_image_path: (state.slots.reviewOriginal || state.slots.input)?.path || null,
      requirements: $("#review-req").value.trim(),
    });
  };
}

function renderCameraQueue() {
  const box = $("#camera-queue-list");
  const countEl = $("#camera-queue-count");
  const runBtn = $("#btn-run-camera-queue");
  if (!box) return;

  const total = state.cameraQueue.length;
  if (countEl) countEl.textContent = `${total} góc`;
  if (runBtn) {
    runBtn.disabled = total === 0;
    runBtn.textContent = `Chạy hàng chờ (${total} góc)`;
  }

  if (!total) {
    box.innerHTML = `<div class="preview-placeholder">Chưa có góc camera nào trong hàng chờ — chọn bộ lọc phía trên hoặc nhập mô tả rồi bấm "+ Thêm vào render"</div>`;
    return;
  }

  box.innerHTML = "";
  state.cameraQueue.forEach((angle, idx) => {
    const row = document.createElement("div");
    row.className = "sync-queue-item";
    const roleLabel = idx === 0 ? "Góc #1 · KEY VIEW" : `Góc #${idx + 1}`;
    row.innerHTML = `
      <span title="${angle}"><span class="role-badge">${roleLabel}</span> ${angle}</span>
      <div>
        ${idx > 0 ? `<button type="button" class="mini-btn" data-cam-up="${idx}">↑</button>` : ""}
        <button type="button" class="mini-btn danger" data-cam-rm="${idx}">Gỡ</button>
      </div>
    `;
    const upBtn = row.querySelector("[data-cam-up]");
    if (upBtn) {
      upBtn.onclick = () => {
        const tmp = state.cameraQueue[idx - 1];
        state.cameraQueue[idx - 1] = state.cameraQueue[idx];
        state.cameraQueue[idx] = tmp;
        renderCameraQueue();
      };
    }
    row.querySelector("[data-cam-rm]").onclick = () => {
      state.cameraQueue.splice(idx, 1);
      renderCameraQueue();
    };
    box.appendChild(row);
  });
}

function initCameraAngleEvents() {
  const chipsWrap = $("#camera-filter-chips");
  const customInput = $("#camera-custom-input");
  const btnAdd = $("#btn-add-camera-queue");
  const btnAddAll = $("#btn-add-all-cameras");
  const btnClear = $("#btn-clear-camera-queue");
  const btnRunQueue = $("#btn-run-camera-queue");
  if (!chipsWrap || !btnAdd) return;

  const addAnglesToQueue = (angles) => {
    let added = 0;
    for (const raw of angles) {
      const cleaned = (raw || "").trim();
      if (!cleaned) continue;
      state.cameraQueue.push(cleaned);
      added++;
    }
    if (added > 0) {
      renderCameraQueue();
      showToast(`Đã thêm ${added} góc camera vào hàng chờ render!`);
    }
    return added;
  };

  chipsWrap.querySelectorAll(".cam-chip").forEach((chip) => {
    chip.onclick = () => {
      const angle = chip.dataset.angle;
      if (state.selectedCameraFilters.has(angle)) {
        state.selectedCameraFilters.delete(angle);
        chip.classList.remove("active");
      } else {
        state.selectedCameraFilters.add(angle);
        chip.classList.add("active");
      }
    };
  });

  const handleAdd = () => {
    const customText = customInput ? customInput.value.trim() : "";
    const toAdd = [];
    if (state.selectedCameraFilters.size > 0) {
      for (const angle of state.selectedCameraFilters) {
        toAdd.push(angle);
      }
      state.selectedCameraFilters.clear();
      chipsWrap.querySelectorAll(".cam-chip").forEach((c) => c.classList.remove("active"));
    }
    if (customText) {
      toAdd.push(customText);
      if (customInput) customInput.value = "";
    }
    if (!toAdd.length) {
      return showToast("Hãy chọn góc camera từ bộ lọc hoặc nhập mô tả góc camera trước.");
    }
    addAnglesToQueue(toAdd);
  };

  btnAdd.onclick = handleAdd;
  if (customInput) {
    customInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        handleAdd();
      }
    });
  }

  if (btnAddAll) {
    btnAddAll.onclick = () => {
      const allAngles = Array.from(
        chipsWrap.querySelectorAll(".cam-chip:not([data-default-cam])")
      ).map((c) => c.dataset.angle);
      addAnglesToQueue(allAngles);
    };
  }

  if (btnClear) {
    btnClear.onclick = () => {
      state.cameraQueue = [];
      renderCameraQueue();
      showToast("Đã xóa toàn bộ hàng chờ góc camera.");
    };
  }

  if (btnRunQueue) {
    btnRunQueue.onclick = async () => {
      if (!state.cameraQueue.length) {
        return showToast("Hàng chờ góc camera đang trống.");
      }
      const prompt =
        $("#render-prompt").value.trim() ||
        "Photorealistic architectural visualization, crisp daylight, physically accurate PBR materials";
      const fnameRaw = $("#render-filename").value.trim();
      const prefix = fnameRaw ? fnameRaw.replace(/\.[^.]+$/, "") : "cam_render";
      try {
        await api("/api/render-camera-queue", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            camera_angles: [...state.cameraQueue],
            prompt,
            input_image_path: state.slots.input?.path || null,
            style_reference_path: state.slots.style?.path || null,
            site_context_reference_path: state.slots.site?.path || null,
            lighting_mood_reference_path: state.slots.mood?.path || null,
            output_prefix: prefix,
            aspect_ratio: state.aspect_ratio,
            image_size: state.image_size,
            target: state.render_target,
            sync_from_first: $("#camera-queue-sync")?.checked ?? true,
            remove_watermark: $("#render-remove-wm")?.checked ?? true,
            arch_config: getArchConfig(),
          }),
        });
        const destLabel = getTargetLabel(state.render_target);
        showToast(`Đã gửi hàng chờ ${state.cameraQueue.length} góc camera tới ${destLabel}!`);
        refreshJobs();
      } catch (err) {
        showToast(`Lỗi chạy hàng chờ: ${err.message}`);
      }
    };
  }
}

function initEvents() {
  initContextPresets();
  initLightingPresets();
  initForegroundPresets();
  initBackgroundPresets();
  initLandscapeTreePresets();
  initCameraAngleEvents();
  initSyncEvents();
  initSessionEvents();
  initAntigravityDispatchButtons();
  $$(".tab").forEach((btn) => {
    btn.onclick = () => switchTab(btn.dataset.tab);
  });

  $$(".chip-group").forEach((group) => {
    const key = group.dataset.bind;
    group.querySelectorAll(".chip").forEach((chip) => {
      chip.onclick = () => {
        group.querySelectorAll(".chip").forEach((c) => c.classList.remove("active"));
        chip.classList.add("active");
        state[key] = chip.dataset.val;
        if (key === "render_target") {
          const runBtn = $("#btn-run-render");
          if (runBtn) {
            runBtn.textContent =
              state.render_target === "gemini"
                ? "Chạy Render trực tiếp trên Chrome"
                : `Chạy Render trên ${getTargetLabel(state.render_target)}`;
          }
        } else if (key === "sync_target") {
          updateSyncTargetUI();
        } else if (key === "video_target") {
          const videoBtn = $("#btn-run-video");
          if (videoBtn) {
            videoBtn.textContent = `Tạo Video trên ${getTargetLabel(state.video_target)}`;
          }
        }
      };
    });
  });

  $$(".preset-chips").forEach((wrap) => {
    if (!wrap.dataset.target) return;
    const category = wrap.dataset.category;
    const targetInput = document.getElementById(wrap.dataset.target);
    if (!targetInput) return;
    wrap.querySelectorAll(".tag").forEach((tag) => {
      tag.onclick = () => {
        if (category && SMART_PROMPT_CATEGORIES[category]) {
          applySmartPromptOption(category, tag.dataset.text, {
            toggleOffIfSame: true,
            notify: true,
          });
          return;
        }
        const cur = targetInput.value.trim();
        const add = tag.dataset.text;
        targetInput.value = cur ? `${cur}, ${add}` : add;
      };
    });
  });

  ["render-prompt", "video-prompt", "sync-material-lock"].forEach((targetId) => {
    const el = document.getElementById(targetId);
    if (el) {
      el.addEventListener("input", () => syncSmartPromptFromTextarea(targetId));
    }
  });

  const dz = $("#dropzone");
  const fi = $("#file-input");
  dz.onclick = () => fi.click();
  fi.onchange = () => {
    uploadFiles(fi.files);
    fi.value = "";
  };
  dz.ondragover = (e) => {
    e.preventDefault();
    dz.classList.add("dragover");
  };
  dz.ondragleave = () => dz.classList.remove("dragover");
  dz.ondrop = (e) => {
    e.preventDefault();
    dz.classList.remove("dragover");
    uploadFiles(e.dataTransfer.files);
  };

  const fiSite = $("#file-site-ref");
  $("#btn-upload-site").onclick = () => fiSite.click();
  fiSite.onchange = () => {
    uploadSingleForSlot(fiSite.files, "site", "Ảnh Hiện trạng & Bối cảnh");
    fiSite.value = "";
  };

  const fiMood = $("#file-mood-ref");
  $("#btn-upload-mood").onclick = () => fiMood.click();
  fiMood.onchange = () => {
    uploadSingleForSlot(fiMood.files, "mood", "Ảnh Mood Ánh sáng");
    fiMood.value = "";
  };

  const btnCompare = $("#btn-toggle-compare");
  if (btnCompare) {
    btnCompare.onclick = () => {
      state.compareMode = !state.compareMode;
      btnCompare.classList.toggle("accent-mini", state.compareMode);
      if (state.compareMode) {
        const after = state.currentPreview || state.outputs.find((x) => x.kind === "image");
        if (!state.slots.input || !after) {
          showToast("Hãy chọn 1 Ảnh góc gốc (cột trái) và 1 Ảnh kết quả (cột phải) để so sánh Trước/Sau.");
          return;
        }
        renderBeforeAfterStage(state.slots.input, after);
        showToast("Đang bật chế độ so sánh Trước / Sau (kéo thanh trượt trên ảnh).");
      } else if (state.currentPreview) {
        setPreview(state.currentPreview);
      }
    };
  }

  $("#btn-refresh").onclick = async () => {
    await refreshAll();
    showToast("Đã làm mới trạng thái & thư viện.");
  };

  function bindLaunchButton(btnId, endpoint, loadingMsg, errPrefix) {
    const btn = $(btnId);
    if (!btn) return;
    btn.onclick = async () => {
      if (btn.disabled) return;
      btn.disabled = true;
      if (loadingMsg) showToast(loadingMsg);
      try {
        const res = await api(endpoint, { method: "POST" });
        showToast(res.message);
        await refreshStatus();
      } catch (err) {
        showToast(`${errPrefix}: ${err.message}`);
      } finally {
        btn.disabled = false;
      }
    };
  }

  bindLaunchButton(
    "#btn-launch-chrome",
    "/api/launch-chrome",
    "Đang mở & đưa Google Chrome Debug lên trước...",
    "Lỗi mở Chrome"
  );
  bindLaunchButton(
    "#btn-launch-gemini-app",
    "/api/launch-gemini-app",
    "Đang khởi chạy & kết nối Gemini Desktop App...",
    "Lỗi mở Gemini App"
  );
  bindLaunchButton(
    "#btn-launch-flow-app",
    "/api/launch-flow-app",
    "Đang khởi chạy & kết nối Google Flow Desktop...",
    "Lỗi mở Google Flow Desktop"
  );
  bindLaunchButton(
    "#btn-launch-flow-web",
    "/api/launch-flow-web",
    "Đang mở & kết nối Google Flow Web trên Chrome CDP...",
    "Lỗi mở Google Flow Web"
  );
  bindLaunchButton(
    "#btn-launch-chatgpt-app",
    "/api/launch-chatgpt-app",
    "Đang khởi chạy & kết nối ChatGPT Desktop App...",
    "Lỗi mở ChatGPT Desktop App"
  );
  bindLaunchButton(
    "#btn-launch-chatgpt",
    "/api/launch-chatgpt",
    "Đang mở & kết nối ChatGPT Web trên Chrome CDP...",
    "Lỗi mở ChatGPT Web"
  );

  $("#btn-run-render").onclick = async () => {
    const rawPrompt = $("#render-prompt").value.trim();
    if (!rawPrompt) return showToast("Vui lòng nhập mô tả Prompt trước khi render.");
    const selectedAngles = Array.from(state.selectedCameraFilters);
    const cameraAngle = selectedAngles.length ? selectedAngles[0] : null;
    try {
      await api("/api/render", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          prompt: rawPrompt,
          camera_angle: cameraAngle,
          input_image_path: state.slots.input?.path || null,
          style_reference_path: state.slots.style?.path || null,
          site_context_reference_path: state.slots.site?.path || null,
          lighting_mood_reference_path: state.slots.mood?.path || null,
          output_filename: $("#render-filename").value.trim() || null,
          aspect_ratio: state.aspect_ratio,
          image_size: state.image_size,
          target: state.render_target,
          remove_watermark: $("#render-remove-wm")?.checked ?? true,
          arch_config: getArchConfig(),
        }),
      });
      const destLabel = getTargetLabel(state.render_target);
      showToast(`Đã gửi lệnh Render tới ${destLabel}! Theo dõi tiến trình ở cột phải.`);
      refreshJobs();
    } catch (err) {
      showToast(`Lỗi: ${err.message}`);
    }
  };

  $("#btn-copy-render-cmd").onclick = () => {
    const prompt = $("#render-prompt").value.trim() || "photorealistic architectural visualization";
    const selectedAngles = Array.from(state.selectedCameraFilters);
    const lines = [
      `Hãy dùng MCP 'gemini-arch-studio' chạy tool render_arch_perspective với các thông số sau:`,
      `- target: "${state.render_target}"`,
      `- aspect_ratio: "${state.aspect_ratio}"`,
      `- image_size: "${state.image_size}"`,
    ];
    if (selectedAngles.length) lines.push(`- camera_angle: "${selectedAngles[0]}"`);
    if (state.slots.input) lines.push(`- input_image_path: "${state.slots.input.path}"`);
    if (state.slots.style) lines.push(`- style_reference_path: "${state.slots.style.path}"`);
    if (state.slots.site) lines.push(`- site_context_reference_path: "${state.slots.site.path}" (tuân thủ quy hoạch lộ giới, không lấn chiếm vỉa hè, hài hòa tuyến phố & tỷ lệ công trình lân cận)`);
    if (state.slots.mood) lines.push(`- lighting_mood_reference_path: "${state.slots.mood.path}" (học phong cách chiếu sáng & bầu khí quyển)`);
    const fname = $("#render-filename").value.trim();
    if (fname) lines.push(`- output_filename: "${fname}"`);
    lines.push(`- prompt: "${prompt}"`);
    lines.push(`Sau khi render xong, hãy gọi review_arch_render để thẩm định (PASS/RETRY).`);
    copyAntigravityCommand(lines.join("\n"));
  };

  $("#btn-run-video").onclick = async () => {
    const prompt = $("#video-prompt").value.trim();
    if (!state.slots.first) return showToast("Vui lòng chọn Khung hình đầu (First Frame).");
    if (!prompt) return showToast("Vui lòng nhập mô tả chuyển động camera.");
    try {
      await api("/api/video", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          prompt,
          first_frame_path: state.slots.first.path,
          last_frame_path: state.slots.last?.path || null,
          output_filename: $("#video-filename").value.trim() || null,
          aspect_ratio: state.video_ratio,
          duration_seconds: Number(state.video_duration),
          target: state.video_target,
        }),
      });
      showToast("Đã gửi lệnh tạo Video! Tiến trình có thể mất 1-4 phút.");
      refreshJobs();
    } catch (err) {
      showToast(`Lỗi: ${err.message}`);
    }
  };

  $("#btn-copy-video-cmd").onclick = () => {
    const prompt = $("#video-prompt").value.trim() || "slow smooth architectural push-in";
    const lines = [
      `Hãy dùng MCP 'gemini-arch-studio' chạy tool generate_arch_video:`,
      `- target: "${state.video_target}"`,
      `- aspect_ratio: "${state.video_ratio}"`,
      `- duration_seconds: ${state.video_duration}`,
    ];
    if (state.slots.first) lines.push(`- first_frame_path: "${state.slots.first.path}"`);
    if (state.slots.last) lines.push(`- last_frame_path: "${state.slots.last.path}"`);
    lines.push(`- prompt: "${prompt}"`);
    copyAntigravityCommand(lines.join("\n"));
  };

  $("#btn-run-review").onclick = async () => {
    if (!state.slots.reviewRendered) {
      return showToast('Vui lòng bấm "Duyệt" ở 1 ảnh kết quả bên phải trước.');
    }
    try {
      await api("/api/review", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          rendered_image_path: state.slots.reviewRendered.path,
          original_image_path: (state.slots.reviewOriginal || state.slots.input)?.path || null,
          requirements: $("#review-req").value.trim(),
        }),
      });
      showToast("Đã gửi lệnh thẩm định lên Gemini Web!");
      refreshJobs();
    } catch (err) {
      showToast(`Lỗi: ${err.message}`);
    }
  };

  $("#btn-copy-review-cmd").onclick = () => {
    const lines = [
      `Hãy dùng MCP 'gemini-arch-studio' chạy tool review_arch_render:`,
      `- rendered_image_path: "${state.slots.reviewRendered?.path || "<chon_anh_render>"}"`,
    ];
    const orig = state.slots.reviewOriginal || state.slots.input;
    if (orig) lines.push(`- original_image_path: "${orig.path}"`);
    lines.push(`- requirements: "${$("#review-req").value.trim()}"`);
    copyAntigravityCommand(lines.join("\n"));
  };

  $("#btn-copy-box").onclick = () => {
    copyAntigravityCommand($("#antigravity-cmd-box").textContent);
  };
}

let _pollTimer = null;

function scheduleNextPoll() {
  clearTimeout(_pollTimer);
  const delayMs = state.hasRunningJobs ? 3500 : 8000;
  _pollTimer = setTimeout(runBackgroundPoll, delayMs);
}

async function runBackgroundPoll() {
  if (document.hidden || state.isPolling) {
    scheduleNextPoll();
    return;
  }
  state.isPolling = true;
  try {
    await refreshAll();
  } catch (err) {
    console.error("Poll error:", err);
  } finally {
    state.isPolling = false;
    scheduleNextPoll();
  }
}

document.addEventListener("visibilitychange", () => {
  if (!document.hidden && !state.isPolling) {
    runBackgroundPoll();
  }
});

const F5_RESET_FLAG_KEY = "phudong_f5_reset_done";
let _isAutoWiping = false;

async function performAutoWipeOnF5() {
  if (_isAutoWiping) return null;
  _isAutoWiping = true;
  try {
    try {
      localStorage.clear();
    } catch (_) {}
    const res = await api("/api/session/reset", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        session_name: null,
        archive_existing: false,
        clear_inputs: true,
        clear_outputs: true,
        clear_jobs: true,
        clear_dispatches: true,
        reset_gemini_chat: false,
      }),
    });
    resetUiWorkspaceState();
    return res;
  } catch (err) {
    console.error("F5 auto-wipe error:", err);
    return null;
  } finally {
    _isAutoWiping = false;
  }
}

window.addEventListener("keydown", async (e) => {
  const isF5 = e.key === "F5";
  const isCtrlR = (e.ctrlKey || e.metaKey) && e.key && e.key.toLowerCase() === "r";
  if (!isF5 && !isCtrlR) return;
  e.preventDefault();
  showToast("Đang xóa toàn bộ dữ liệu cũ và làm mới ứng dụng...");
  await performAutoWipeOnF5();
  try {
    sessionStorage.setItem(F5_RESET_FLAG_KEY, "1");
  } catch (_) {}
  window.location.reload();
});

async function bootstrapStudio() {
  initEvents();
  updateSyncTargetUI();
  refreshSlots();
  renderCameraQueue();
  loadSkills();
  renderSyncQueue();

  let navType = "";
  try {
    const navEntries = performance.getEntriesByType("navigation");
    navType = navEntries && navEntries.length ? navEntries[0].type : "";
  } catch (_) {}

  let wipedBeforeReload = false;
  try {
    wipedBeforeReload = sessionStorage.getItem(F5_RESET_FLAG_KEY) === "1";
    if (wipedBeforeReload) sessionStorage.removeItem(F5_RESET_FLAG_KEY);
  } catch (_) {}

  if (navType === "reload" && !wipedBeforeReload) {
    await performAutoWipeOnF5();
    showToast("Đã tự động xóa toàn bộ dữ liệu cũ (F5) và khởi tạo phiên mới!");
  } else if (wipedBeforeReload) {
    showToast("Đã tự động xóa toàn bộ dữ liệu cũ (F5) và khởi tạo phiên mới!");
  }

  refreshAll().finally(scheduleNextPoll);
}

bootstrapStudio();
