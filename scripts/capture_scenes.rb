# frozen_string_literal: true

# Script Ruby cho SketchUp Desktop:
# Xuat anh 2D sach (1920x1080, khong dinh truc toa do, khu rang cua) vao thu muc inputs/
# Cach dung:
#   - Chay qua Ruby Console cua SketchUp hoac qua MCP tool cua sketchup-mcp.
#   - Mac dinh xuat vao: <PROJECT_ROOT>/inputs/

require 'fileutils'

module ArchStudioCapture
  DEFAULT_OUTPUT_DIR = File.expand_path('../inputs', __dir__)

  def self.export_current_view(output_dir: DEFAULT_OUTPUT_DIR, filename: nil, width: 1920, height: 1080)
    model = Sketchup.active_model
    raise 'Khong tim thay model SketchUp dang mo.' unless model

    FileUtils.mkdir_p(output_dir)
    view = model.active_view
    rendering_options = model.rendering_options

    prev_axes = rendering_options['DisplaySketchAxes']
    prev_guides = rendering_options['DisplayConstructionGeometry']
    prev_sections = rendering_options['DisplaySectionPlanes']

    begin
      rendering_options['DisplaySketchAxes'] = false
      rendering_options['DisplayConstructionGeometry'] = false
      rendering_options['DisplaySectionPlanes'] = false
      view.refresh

      stamp = Time.now.strftime('%Y%m%d_%H%M%S')
      safe_name = filename && !filename.strip.empty? ? filename.strip : "su_view_#{stamp}.png"
      safe_name += '.png' unless safe_name.downcase.end_with?('.png', '.jpg', '.jpeg')
      out_path = File.join(output_dir, safe_name)

      ok = view.write_image(
        filename: out_path,
        width: width,
        height: height,
        antialias: true,
        transparent: false,
        compression: 0.9
      )
      raise "Khong the xuat anh tai #{out_path}" unless ok

      puts "[ArchStudioCapture] Da xuat: #{out_path}"
      out_path
    ensure
      rendering_options['DisplaySketchAxes'] = prev_axes
      rendering_options['DisplayConstructionGeometry'] = prev_guides
      rendering_options['DisplaySectionPlanes'] = prev_sections
      view.refresh
    end
  end

  def self.export_all_scenes(output_dir: DEFAULT_OUTPUT_DIR, width: 1920, height: 1080)
    model = Sketchup.active_model
    raise 'Khong tim thay model SketchUp dang mo.' unless model

    pages = model.pages
    if pages.count == 0
      return [export_current_view(output_dir: output_dir, filename: 'scene_01_active.png', width: width, height: height)]
    end

    exported = []
    pages.each_with_index do |page, idx|
      pages.selected_page = page
      model.active_view.refresh
      safe_label = page.name.gsub(/[^0-9A-Za-z_\-]/, '_')
      fname = format('scene_%02d_%s.png', idx + 1, safe_label)
      exported << export_current_view(output_dir: output_dir, filename: fname, width: width, height: height)
    end
    exported
  end
end

# Khi nap truc tiep trong SketchUp Ruby Console, tu dong xuat toan bo scenes:
if defined?(Sketchup) && Sketchup.active_model
  ArchStudioCapture.export_all_scenes
end
