bl_info = {     "name": "Export OpenRails/MSTS Shape File(.s)",
                "author": "Wayne Campbell/Pete Willard",
                "version": (5, 4, 0),
                "blender": (3, 8, 0),
                "location": "File > Export > OpenRails/MSTS (.s)",
                "description": "Export file to OpenRails/MSTS .S format",
                "category": "Import-Export"}

# Updated for Blender 4.0+ compatibility with fallback for older versions
# Version 4.6


'''
COPYRIGHT 2026 by Wayne Campbell/Pete Willard

	This program is free software: you can redistribute it and/or modify
    it under the terms of the GNU General Public License as published by
    the Free Software Foundation, either version 3 of the License, or
    (at your option) any later version.

    This program is distributed in the hope that it will be useful,
    but WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
    GNU General Public License for more details.

    A copy of the GNU General Public License is included in this distribution package
    or may be found here <http://www.gnu.org/licenses/>.

For complete documentation, and CONTACT info see the Instructions included in the distribution package.



REVISION HISTORY
2026-12-07      Released V5.4.0  - pkw - Compress S File export option: compressed binary S file ( SIMISA@F, as MSTS/FFEDIT ) using bundled ORZIP 1.2.0, checked by reading it back
2026-11-17      Released V5.3.2  - pkw - Fixed reflection map UV op crash ( op -> eachop ); meshes without a 'UVMap' export their render UV map instead of failing
2026-11-02      Released V5.3.1  - pkw - PBR output matches GOKU's TSRE excerpt: <material>_Pbr prim states, tex_idxs always 3, PBR shaders after classic, z bias 0, ESD_TSREMaterial lines in <shape>.sd
2026-11-02      Released V5.3.0  - pkw - PBR materials ( Open Rails only ): PbrTexDiff/BlendAPbrTexDiff, base/ORM/normal textures, .s.tsre.json factors sidecar
2026-10-15      Released V5.2.6  - pkw - Export info schema 2: WHEELS/BOGIE running gear, COUPLER_F/R marker empties, warnings
2026-09-18      Released V5.2.5  - pkw - Added OpenRails/MSTS export info sidecar reports
2026-09-10      Released V5.2.4  - pkw - Copy source texture file when no matching ACE/DDS texture exists
2026-09-10      Released V5.2.3  - pkw - Added optional copy of referenced ACE/DDS textures beside exported S files
2026-09-10      Released V5.2.2  - pkw - Added SNAP object-name keyword to retain export hierarchy without using animation keywords
2026-08-02      Released V5.2.1  - pkw - Blender 5.2 Action slot/f-curve compatibility and export cancel callback fix
2026-07-15      Released V5.2  - pkw - Blender 5.2 LTS compatibility verification.
2026-05-26      Released V5.0  - pkw - Version 5.x Compatibility - shader node update fixed for 5
2025-01-25      Released V4.8  - pkw - Version 4.5 Compatibility - shader node update
2025-01-19      Released V4.7  - pkw - Fix for the deprecated specular which is now IOR (Index of Refraction) in 4.x
                Note: It was causing the "recreateShaderNodes function to fail and cause the material nodes to all become disconnected.
2024-12-12      Released V4.6  - pkw - Fix for the deprecated to.mesh in 4.x
2024-04-03      Released V4.5  - pkw - Handling issues created by Blender 4.1 deprecating smoothing related APIs.
2023-07-13      Released V4.4  - pkw
                Added support for exporting texture references as DDS files instead of just ACE files using a checkbox.
                Like the ACE file export, it changes *ALL* texture references to DDS when checked.
2019-07-23      Released V4.3
                Improved instructions around linking a part to multiple LOD collections
                Fixed program error - no material slots, or empty material slot
2019-07-21      Released V4.2 for testing
                Added HierarchyOptimization
                Added FastExport - improves speed 25 x
                Restructured AddMesh, AddTriangle with MSTSMaterialsDetail structure to improve performance
                Indexed vertices for faster export ( eg speedup by 3 times )
2019-07-18      Released V4.1 to beta testers
                Modified install package to work with 'Install from file..'
                Fixed ShapeViewer crashes on animations(0)
2019-07-17      Released V4.0 to beta testers
                Updated for Blender 2.8
2017-09-12      Released as V 3.5
                added SubObjID to SubObjectHeader per report from 'Spike'
                added support for Auto Smoothing per http://www.elvastower.com/forums/index.php?/topic/30491-blender-auto-smooth-and-msts-export/
2016-01-11      Released as V 3.4
                strip periods (.) from object names
                fixes to LOD inheritance
                remember RetainNames setting
                file export dialog, default to .s extension
2016-01-10      Testing as V 3.3
                Added RetainNames option
                Fixed bounding sphere bug
                Trimmed most numbers to 6 decimal places to reduce output file size
2016-01-10      Testing as V 3.2
                Documented hidden option to use Railworks style LOD naming
                Documented setting MAX values in Custom Properties
                Fixed AttributeError: 'NoneType' object has no attribute 'game_settings'
2016-01-09      Testing as V 3.1
                Added MipMapLODBias setting
                Fixed bug, untextured faces - AttributeError: 'NoneType' object has no attribute 'name'
                Implemented MSTS sub_object flags for sorting alpha blended faces ( not needed for OR )
                Implement MSTS sub_object flags for specularity ( not needed for OR )
                Added Alpha Sorted Transparency option to MSTS Material
                Improved descriptions and naming of MSTS Material settings
                Fixed MSTS Lighting value not being saved
                Sped up iVertexAdd, iNormalAdd, etc,  with spatial tree indexing, etc
2016-01-08      Testing as V 3.0
                Fix for WHEELS13, WHEELS23
                Changed use_shadeless, from selecting Cruciform, now done with MSTS Lighting
                Added MSTS Material panel for lighting options, etc
                Added support for Railworks style LOD naming
2015-11-11      Released as V 2
                Changed prim_state labels to be compatible with Polymaster
2013-11-01      Initial Release as V 2.6.3


TODO FUTURE
    - add a progress bar ( when available in the Blender API ) Still not available in 20205.
    - document or remove hidden Normals override options ( superceded by Blender's new Normals Modifier )

IDEAS FUTURE
    - add support for curves, particle systems, dupliverts
    - support undocumented MSTS capability, eg
        - Wrap, Clamp, Extend etc
        - double sided faces (still can't do then correctly in Blender 4.x)
        - bump mapping and environmental reflections
        - AddATex, SubractATex, etc and other undocumented shaders
        - zBias
        - use of lod_control objects to improve LOD efficiency
    - option to export texture files
    - option to compress shape file
    - options to generate .SD, .ENG, .WAG or .REF

'''

import bpy
import filecmp
import json
import os
import re
import shutil
from math import radians
from bpy.props import StringProperty, EnumProperty, BoolProperty
import mathutils
from mathutils import *

class MyException( Exception ):
        pass

MaxVerticesPerPrimitive = 8000     # 8000 OK 20000 Fails
MaxVerticesPerSubObject = 15000      # 15000 OK 20000 Fails, Note: Spike reports 14000 failed, he uses 12000

FastExport = True       # do less compaction to reduce export time at cost of slightly larger file size
                        # no impact on frame rates for most files, very large files may see a couple of additional Draw calls
                        # eg L1-huge.blend exports in 28 sec vs 11 min 42 sec, file size = 63,628,192  vs 55,423,130 bytes

HierarchyOptimization = True  # gives better triangle fill, reduces subobject splitting in middle of primitive,
                              # creates new subobjects for each hierarchy level
                              # should improve frame rates by reducing Draw Calls, and creating smaller vertex sets, where possible
                              # yet places multiple primitives in a subobject when vertex sharing across large vertex sets make sense

RetainNames = False   # user option, when true, the exporter disables mesh
                      # consolidation and hierarchy collapse optimizations
                      # reduces frame rates due to more Draw Calls
UseDDS = False
CopyTextures = False
WriteExportInfo = True
CompressShape = False     # write the .s as compressed binary ( SIMISA@F + JINX0s1b ) via orzip_vendor
ExportPbrMaterials = {}   # PBR ( Open Rails only ) materials in the current export: { name: ( hasOrm, hasNormal ) }
ExportSdWarnings = []     # .SD ESD_TSREMaterial notes from the current export
ExportUVLayerNotes = set()  # objects exported with a UV map not named 'UVMap' ( noted once per export )

BlenderVersion = bpy.app.version    # returns tuple of (major, minor, subversion)


#####################################

from bpy_extras.io_utils import ExportHelper, ImportHelper  # gives access to the FileSelectParams

ProgressIndicator = 0.0   # spins from 0 to 1
ProgressContext = None

def UpdateProgress():    # this is the little cursor counter progress indicator ( all thats available in Blender's API )

    global ProgressIndicator
    global ProgressContext
    if ProgressContext != None and getattr(ProgressContext, "window_manager", None) != None:
        ProgressContext.window_manager.progress_update(ProgressIndicator)
    ProgressIndicator += 0.0001
    if ProgressIndicator > 1.0:
        ProgressIndicator = 0

# Function to get mesh depending on Blender version
# The returned mesh is temporary data owned by evaluated_obj and must be released
# with release_evaluated_mesh(evaluated_obj) when processing is complete.
def get_evaluated_mesh(obj):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    evaluated_obj = obj.evaluated_get(depsgraph)

    if BlenderVersion < (4, 1, 0):
        # Pre-Blender 4.1, use the standard evaluated object approach
        mesh = evaluated_obj.to_mesh()
    else:
        # Blender 4.1+ needs the depsgraph passed when preserving data layers
        mesh = evaluated_obj.to_mesh(preserve_all_data_layers=True, depsgraph=depsgraph)

    return evaluated_obj, mesh


def release_evaluated_mesh(evaluated_obj):
    if evaluated_obj != None:
        evaluated_obj.to_mesh_clear()


class ExportHelper:
    filepath : StringProperty(
            name="File Path",
            description="Filepath used for exporting the file",
            maxlen=1024,
            subtype='FILE_PATH',
            )

    # set up the FileSelectParams
    filename_ext = ".s"
    filter_glob : StringProperty(default="*.s", options={'HIDDEN'})


class MSTSExporter(bpy.types.Operator, ExportHelper):


    bl_idname = "export.msts_s"
    bl_description = 'Export to OpenRails/MSTS .s file'
    bl_label = "Export OpenRails/MSTS S"
    bl_space_type = "PROPERTIES"
    bl_region_type = "WINDOW"
    bl_options = {'UNDO'}

    filepath : StringProperty(subtype='FILE_PATH')

    def invoke(self, context, event):

        settings = context.scene.msts

        # set up default path
        blend_filepath = context.blend_data.filepath
        if not blend_filepath:
            blend_filepath = "untitled"
        else:
            blend_filepath = os.path.splitext(blend_filepath)[0]
        self.filepath = blend_filepath + self.filename_ext

        # override with last used path if it looks good
        if settings.SFilepath != "":
            lastSavedPath = os.path.abspath( bpy.path.abspath( settings.SFilepath ) )
            lastSavedFolder = os.path.split(lastSavedPath)[0]
            if os.path.exists( lastSavedFolder ):
                self.filepath = lastSavedPath

        WindowManager = context.window_manager
        WindowManager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def draw( self, context ):

        settings = context.scene.msts

        layout = self.layout

        layout.prop( self, "filepath" )
        layout.prop( settings, "RetainNames" )
        layout.prop( settings, "UseDDS" )
        layout.prop( settings, "CopyTextures" )
        layout.prop( settings, "WriteExportInfo" )
        layout.prop( settings, "CompressShape" )
        if settings.CompressShape:
            layout.label( text = "Binary like MSTS shapes; not readable as text" )

    def execute(self, context):

        settings = context.scene.msts

        global RetainNames
        RetainNames = settings.RetainNames
        global UseDDS
        UseDDS = settings.UseDDS
        global CopyTextures
        CopyTextures = settings.CopyTextures
        global WriteExportInfo
        WriteExportInfo = settings.WriteExportInfo
        global CompressShape
        CompressShape = settings.CompressShape

        #Append .s
        exportPath = bpy.path.ensure_ext(self.filepath, ".s")
        settings.SFilepath = TryGetRelPath( exportPath )

        # Validate root object
        rootName = 'MAIN'
        rootCollection = bpy.context.scene.collection.children.get( rootName )
        if rootCollection == None:
            print()
            print( "ERROR: MAIN not found in Scene Collection.")
            self.report( {'ERROR'}, "MAIN not found in Scene Collection" )
            return {'CANCELLED' }

        #force out of edit mode
        if bpy.context.mode != 'OBJECT':
            bpy.ops.object.mode_set( mode = 'OBJECT' )

        #Export
        print()
        print( "EXPORTING "+rootName + " TO " + exportPath )
        print()
        global ProgressContext
        ProgressContext = context
        context.window_manager.progress_begin( 0,1 )   # progress bar indication ( forthcoming feature )
        UpdateProgress()
        try:
            ExportShapeFile( rootName, exportPath )

            print( "FINISHED OK" )
            if len( ExportPbrMaterials ) > 0:
                self.report( {'WARNING'}, "Finished OK - Open Rails only: shape uses PBR materials" )
            elif CompressShape:
                self.report( {'INFO'}, "Finished OK - compressed S file" )
            else:
                self.report( {'INFO'}, "Finished OK" )
            return {"FINISHED"}
        except MyException as error:   # when we raise an error it comes here
            context.window_manager.progress_end()
            print( "ERROR: " + ' '.join(error.args) )
            self.report( {'WARNING'}, ' '.join(error.args) )
            return { "CANCELLED" }
        # all other exceptions are passed up for traceback
        finally:
            context.window_manager.progress_end()

    def cancel( self, context ):
        print( "Export cancelled" )


def menu_func(self, context):
    self.layout.operator(MSTSExporter.bl_idname, text="OpenRails/MSTS (.s)")


def registered_classes():
    return (
        msts_material_props,
        msts_scene_props,
        MSTS_OT_apply_material_settings,
        MSTS_OT_rebuild_shader_nodes,
        msts_material_panel,
        MSTSExporter,
    )


def unregister_class_safe(blender_class):
    try:
        bpy.utils.unregister_class(blender_class)
    except RuntimeError:
        pass


def remove_export_menu_safe():
    try:
        bpy.types.TOPBAR_MT_file_export.remove(menu_func)
    except (RuntimeError, ValueError):
        pass


def register():
    # Avoid duplicate menu entries during script reloads.
    remove_export_menu_safe()

    property_classes = registered_classes()[0:2]
    ui_classes = registered_classes()[2:]

    for blender_class in property_classes:
        bpy.utils.register_class(blender_class)

    bpy.types.Material.msts = bpy.props.PointerProperty(type=msts_material_props)   # add the properties to the material type
    bpy.types.Scene.msts = bpy.props.PointerProperty(type=msts_scene_props)

    for blender_class in ui_classes:
        bpy.utils.register_class(blender_class)

    bpy.types.TOPBAR_MT_file_export.append(menu_func)                             # add the exporter to the menu


def unregister():
    remove_export_menu_safe()

    property_classes = registered_classes()[0:2]
    ui_classes = registered_classes()[2:]

    for blender_class in reversed(ui_classes):
        unregister_class_safe(blender_class)

    if hasattr(bpy.types.Scene, "msts"):
        del bpy.types.Scene.msts
    if hasattr(bpy.types.Material, "msts"):
        del bpy.types.Material.msts

    for blender_class in reversed(property_classes):
        unregister_class_safe(blender_class)

'''
************************ THE GUI *******************************
'''


#####################################
# find an image with the specified path, or create it
def GetImage( filepath ):

    return bpy.data.images.load( filepath, check_existing = True )


#####################################
# recreate the shader nodes to represent the msts settings
""" def RecreateShaderNodes( m ):

    # remove any existing nodes
    m.use_nodes = True
    m.node_tree.nodes.clear()
    m.node_tree.links.clear()
    # create the nodes
    MNode = m.node_tree.nodes.new('ShaderNodeOutputMaterial')
    BNode = m.node_tree.nodes.new('ShaderNodeBsdfPrincipled')
    TNode = m.node_tree.nodes.new('ShaderNodeTexImage')
    UNode = m.node_tree.nodes.new('ShaderNodeUVMap')
    # layout the shader screen
    MNode.location.x = 300
    BNode.location.x = 0
    TNode.location.x = -300
    UNode.location.x = -550
    # Set active node
    MNode.select = False
    BNode.select = False
    TNode.select = False
    UNode.select = False
    m.node_tree.nodes.active = None
    # setup specularity

    if BlenderVersion < (4, 0, 0):
        if m.msts.Lighting == 'SPECULAR25':
            BNode.inputs['Specular'].default_value = 0.1
            BNode.inputs['Roughness'].default_value = 0.3
        elif m.msts.Lighting == 'SPECULAR750':  
            BNode.inputs['Specular'].default_value = 0.1
            BNode.inputs['Roughness'].default_value = 0.1
        else:
            BNode.inputs['Specular'].default_value = 0.0
            BNode.inputs['Roughness'].default_value = 1.0
    else:
        if m.msts.Lighting == 'SPECULAR25':
            BNode.inputs['IOR'].default_value = 0.1
            BNode.inputs['Roughness'].default_value = 0.3
        elif m.msts.Lighting == 'SPECULAR750':  
            BNode.inputs['IOR'].default_value = 0.1
            BNode.inputs['Roughness'].default_value = 0.1
        else:
            BNode.inputs['IOR'].default_value = 0.0
            BNode.inputs['Roughness'].default_value = 1.0
         
    # setup image
    if os.path.exists( bpy.path.abspath(m.msts.BaseColorFilepath) ):
        TNode.image = GetImage( m.msts.BaseColorFilepath )

    # setup uvs
    UNode.uv_map = 'UVMap'
    # link the nodes
    m.node_tree.links.new(MNode.inputs['Surface'],BNode.outputs['BSDF'])
    m.node_tree.links.new(BNode.inputs['Base Color'],TNode.outputs['Color'])
    if m.msts.Transparency != "OPAQUE":
        m.node_tree.links.new(BNode.inputs['Alpha'],TNode.outputs['Alpha'])
    m.node_tree.links.new(TNode.inputs['Vector'],UNode.outputs['UV'])
    # TODO Add support for additional msts lighting modes, eg cruciform, etc """

def RecreateShaderNodes(m):
    """Safely recreate shader nodes across Blender 3.6 → 5.x."""

    if m == None:
        return

    m.use_nodes = True
    if m.node_tree == None:
        print(f"Unable to recreate shader nodes for '{m.name}': material has no node tree")
        return

    nodes = m.node_tree.nodes
    links = m.node_tree.links

    def first_socket(sockets, names):
        for name in names:
            socket = sockets.get(name)
            if socket != None:
                return socket
        return None

    def safe_link(input_socket, output_socket):
        if input_socket != None and output_socket != None:
            links.new(input_socket, output_socket)

    def set_socket_default(socket, value):
        if socket != None and hasattr(socket, "default_value"):
            socket.default_value = value

    # Clear existing nodes. This is intentionally destructive, but this function
    # is only called by the explicit "Rebuild MSTS Shader Nodes" operator.
    nodes.clear()

    # Create required nodes
    output = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    tex = nodes.new("ShaderNodeTexImage")
    uv = nodes.new("ShaderNodeUVMap")

    # Layout positions
    output.location = (300, 0)
    bsdf.location = (0, 0)
    tex.location = (-300, 0)
    uv.location = (-550, 0)

    # --- Image Texture ---
    base_color_filepath = getattr(m.msts, "BaseColorFilepath", "")
    if base_color_filepath:
        img_path = bpy.path.abspath(base_color_filepath)
        if os.path.isfile(img_path):
            try:
                tex.image = bpy.data.images.load(img_path, check_existing=True)
            except RuntimeError as error:
                print(f"Unable to load image '{img_path}' for material '{m.name}': {error}")

    # --- Connect nodes safely ---
    safe_link(first_socket(bsdf.inputs, ["Base Color", "BaseColor"]), tex.outputs.get("Color"))

    transparency = getattr(m.msts, "Transparency", "OPAQUE")
    if transparency != "OPAQUE":
        safe_link(bsdf.inputs.get("Alpha"), tex.outputs.get("Alpha"))

    safe_link(tex.inputs.get("Vector"), uv.outputs.get("UV"))
    safe_link(output.inputs.get("Surface"), first_socket(bsdf.outputs, ["BSDF", "Shader"]))

    # --- Lighting / specularity handling ---
    lighting = getattr(m.msts, "Lighting", "NORMAL")
    roughness_input = bsdf.inputs.get("Roughness")

    if lighting == 'SPECULAR25':
        specular_value = 0.1
        ior_value = 1.25
        roughness_value = 0.3
    elif lighting == 'SPECULAR750':
        specular_value = 0.1
        ior_value = 1.75
        roughness_value = 0.1
    else:
        specular_value = 0.0
        ior_value = 1.0
        roughness_value = 1.0

    set_socket_default(roughness_input, roughness_value)

    # Prefer feature detection over Blender version checks. Different Blender
    # versions have used Specular, Specular IOR Level, and/or IOR sockets on the
    # Principled BSDF node.
    specular_input = first_socket(bsdf.inputs, ["Specular", "Specular IOR Level"])
    ior_input = bsdf.inputs.get("IOR")

    if specular_input != None:
        set_socket_default(specular_input, specular_value)
    if ior_input != None:
        set_socket_default(ior_input, ior_value)

    # --- PBR ( Open Rails only ) ORM and normal textures ---
    if getattr(m.msts, "Shading", "CLASSIC") == 'PBR':

        def load_pbr_image(filepath, label, location):
            if not filepath:
                return None
            img_path = bpy.path.abspath(filepath)
            if not os.path.isfile(img_path):
                return None
            node = nodes.new("ShaderNodeTexImage")
            node.label = label
            node.location = location
            try:
                node.image = bpy.data.images.load(img_path, check_existing=True)
                node.image.colorspace_settings.name = 'Non-Color'
            except (RuntimeError, TypeError) as error:
                print(f"Unable to load {label} image '{img_path}' for material '{m.name}': {error}")
            safe_link(node.inputs.get("Vector"), uv.outputs.get("UV"))
            return node

        # ORM like glTF: red = occlusion ( not used by Blender ), green = roughness, blue = metallic
        orm = load_pbr_image(getattr(m.msts, "OrmFilepath", ""), "ORM", (-600, -300))
        if orm != None:
            separate = nodes.new("ShaderNodeSeparateColor") if hasattr(bpy.types, "ShaderNodeSeparateColor") else nodes.new("ShaderNodeSeparateRGB")
            separate.location = (-300, -300)
            safe_link(first_socket(separate.inputs, ["Color", "Image"]), orm.outputs.get("Color"))
            safe_link(bsdf.inputs.get("Roughness"), first_socket(separate.outputs, ["Green", "G"]))
            safe_link(bsdf.inputs.get("Metallic"), first_socket(separate.outputs, ["Blue", "B"]))

        normal = load_pbr_image(getattr(m.msts, "NormalFilepath", ""), "Normal", (-600, -600))
        if normal != None:
            normal_map = nodes.new("ShaderNodeNormalMap")
            normal_map.location = (-300, -600)
            normal_map.uv_map = 'UVMap'
            safe_link(normal_map.inputs.get("Color"), normal.outputs.get("Color"))
            safe_link(bsdf.inputs.get("Normal"), normal_map.outputs.get("Normal"))

    # Set active and finalize
    m.node_tree.nodes.active = bsdf
    print(f"Shader updated for '{m.name}' ({bpy.app.version_string})")




#####################################
# called when the MSTS material panel settings are changed
def SetDefaultViewportShading( screenName ):

    for screen in bpy.data.screens:
        if screen.name == screenName:

            area = next(area for area in screen.areas if area.type == 'VIEW_3D')
            space = next(space for space in area.spaces if space.type == 'VIEW_3D')

            space.shading.show_backface_culling = True
            space.shading.color_type = 'TEXTURE'
            space.shading.light = 'STUDIO'

            return

    print( "Warning: Screen " + screenName + " not found while setting viewport shading." )

# Show specified image in active UV window
def SetUVWindowImage( context, image ):

    if image != None:
        for eachArea in context.screen.areas:
            if eachArea.type == 'IMAGE_EDITOR':
                for eachSpace in eachArea.spaces:
                    if eachSpace.type == 'IMAGE_EDITOR':
                        eachSpace.image = image
                        return
    return

# Show specified image path in active UV window
def SetUVWindowImagePath( context, imagePath ):

    if os.path.exists( bpy.path.abspath(imagePath) ):
        image = GetImage( imagePath )
        SetUVWindowImage( context, image )


#####################################
# called when the image is changed in the MSTS material panel
# changes material name to match and updates material settings
def UpdateMSTSImage( self, context ):

    if hasattr(context, 'material'):
        if context.material != None:
            mstsmaterial= context.material.msts
            if mstsmaterial.UpdateNodes:

                materialName = bpy.path.display_name_from_filepath( mstsmaterial.BaseColorFilepath )

                if not materialName in bpy.data.materials:
                    context.material.name = materialName
                #else:
                    # if the suggested material name already exists,
                    # then leave it up to the user to sort it out

                SetUVWindowImagePath( context, mstsmaterial.BaseColorFilepath )

    UpdateMSTSMaterial( self, context )




#####################################
# apply MSTS material settings to Blender material display properties
# intentionally does not change shader nodes or viewport state
def ApplyMSTSMaterialSettings( material ):

    if material == None:
        return

    material.use_backface_culling = True

    transparency = material.msts.Transparency

    if transparency == "OPAQUE":
        material.blend_method = "OPAQUE"
    elif transparency == "CLIP":
        material.blend_method = "CLIP"
    elif transparency == "ALPHA":
        material.blend_method = "BLEND"
    elif transparency == "ALPHA_SORT":
        material.blend_method = "BLEND"

#####################################
# called when the MSTS material panel settings are changed
# intentionally non-destructive: property edits only store MSTS exporter metadata
# shader nodes and viewport state must be changed by explicit user actions
def UpdateMSTSMaterial( self, context ):

    return

#####################################
# return the active material in both Properties editor and fallback contexts
# Blender background/operator tests may not provide context.material.
def ActiveMSTSMaterial(context):

    material = getattr(context, "material", None)
    if material == None:
        active_object = getattr(context, "object", None)
        if active_object != None:
            material = getattr(active_object, "active_material", None)

    if material != None and hasattr(material, "msts"):
        return material

    return None

#####################################
# Explicitly apply MSTS material settings to Blender material display properties
# Specifically due to Blender 5.x changes, this is no longer automatically applied when the user changes 
# the settings in the MSTS Material panel, but instead requires the user to click 
# "Apply MSTS Material Settings" button. This is to avoid unintended destructive changes to the shader 
# nodes when the user is just trying to edit the MSTS metadata properties.
class MSTS_OT_apply_material_settings(bpy.types.Operator):
    bl_idname = "material.msts_apply_material_settings"
    bl_label = "Apply MSTS Material Settings"
    bl_description = "Apply MSTS transparency settings to the Blender material without changing shader nodes"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return ActiveMSTSMaterial(context) != None

    def execute(self, context):
        ApplyMSTSMaterialSettings(ActiveMSTSMaterial(context))
        return {'FINISHED'}

#####################################
# explicitly rebuild MSTS shader nodes for the active material
class MSTS_OT_rebuild_shader_nodes(bpy.types.Operator):
    bl_idname = "material.msts_rebuild_shader_nodes"
    bl_label = "Rebuild MSTS Shader Nodes"
    bl_description = "Replace this material's shader node tree with a simple MSTS-compatible shader setup"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return ActiveMSTSMaterial(context) != None

    def execute(self, context):
        material = ActiveMSTSMaterial(context)
        ApplyMSTSMaterialSettings(material)
        RecreateShaderNodes(material)
        return {'FINISHED'}

#####################################
class msts_material_panel(bpy.types.Panel):
    """Creates a Panel in the material context of the properties editor"""
    bl_label = "MSTS Materials"
    bl_idname = "MATERIAL_PT_msts"
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = "material"

    def draw(self, context):   # see bpy.context for info on available context's

        material = ActiveMSTSMaterial(context)
        if material != None:
            mstsmaterial= material.msts

            layout = self.layout
            layout.use_property_split = True
            layout.use_property_decorate = False

            # Create a simple row.
            col = layout.column(align = True )
            col.prop(mstsmaterial, property="Transparency" )
            col.prop(mstsmaterial, property="Lighting" )
            col.prop(mstsmaterial, property="MipMapLODBias")  # this should be a texture property
                                                              # not a material property
                                                              # but here is simpler for the user to find
            col.prop(mstsmaterial, property="BaseColorFilepath" )
            col.prop(mstsmaterial, property="UpdateNodes" )
            col.separator()
            col.prop(mstsmaterial, property="Shading" )
            if mstsmaterial.Shading == 'PBR':
                col.prop(mstsmaterial, property="OrmFilepath" )
                col.prop(mstsmaterial, property="NormalFilepath" )
                box = col.box()
                box.label( text = "Open Rails only: MSTS cannot display PBR materials", icon = 'ERROR' )
                box.label( text = "Blank paths use images linked in the shader nodes" )
            col.separator()
            col.operator("material.msts_apply_material_settings", icon='CHECKMARK')
            col.operator("material.msts_rebuild_shader_nodes", icon='NODETREE')


#####################################
class msts_material_props(bpy.types.PropertyGroup):
    # define custom material properties,  ie material.msts.shadername   note: these prop's will be saved in the blend file

    Transparency : bpy.props.EnumProperty(
                name="Transparency",
                description="Controls handling of alpha channel.",
                items = [ ( "OPAQUE",   "Solid Opaque",         "Alpha channel is ignored" ),
                          ( "CLIP",     "Transparency On/Off",  "Transparent if alpha value below a threshold" ),
                          ( "ALPHA",    "Alpha Blended",        "Alpha value blends from transparent up to opaque" ),
                          ( "ALPHA_SORT","Alpha Sorted",        "Alpha blending with depth sort" )
                        ],
                default="OPAQUE",
                )

    Lighting : bpy.props.EnumProperty(
                name="Lighting",
                description="Adjusts light and shadow",
                items = [ ("NORMAL",         "Normal",       "Sun facing surfaces are lit and opposite are shaded" ),
                          ("SPECULAR25",     "Specular 25",  "Strong specular highlight" ),
                          ("SPECULAR750",    "Specular 750", "Small specular highlight" ),
                          ("FULLBRIGHT",     "Full Bright",  "Shaded surfaces appear lit" ),
                          ("HALFBRIGHT",     "Half Bright",  "Shaded surfaces appear partly lit" ),
                          ("DARK",           "Dark",         "Sun facing surfaces appear fully shaded" ),
                          ("CRUCIFORM",      "Cruciform",    "Indirect ambient lighting only" ),
                          ("EMISSIVE",       "Emissive",     "Surfaces emit light at night" )
                        ],
                default="NORMAL",
                )

    MipMapLODBias : bpy.props.FloatProperty(
                name="Mip Bias",
                description="Controls sharpness of the image, default = -3",
                default = 0,
                soft_max = 8,
                soft_min = -8,
                precision = 1,
                step = 100
                )

    BaseColorFilepath : StringProperty(
                description = 'The texture image file path.',
                subtype='FILE_PATH',
                )

    UpdateNodes : BoolProperty(
                name='Legacy Update Shader',
                description = 'Legacy setting kept for compatibility. Use Rebuild MSTS Shader Nodes to update shader nodes.',
                default = True ,
                )

    # PBR materials are an Open Rails only option; Classic is the MSTS compatible default
    Shading : bpy.props.EnumProperty(
                name="Shading",
                description="Choose Classic for MSTS and Open Rails, or PBR for Open Rails only",
                items = [ ( "CLASSIC", "Classic (MSTS + Open Rails)", "Standard MSTS shaders that work in MSTS and Open Rails" ),
                          ( "PBR",     "PBR (Open Rails only)",       "Physically based material with base color, ORM and normal textures. MSTS cannot display it" )
                        ],
                default="CLASSIC",
                )

    OrmFilepath : StringProperty(
                name = 'ORM Texture',
                description = 'PBR only: texture with ambient Occlusion in red, Roughness in green and Metallic in blue. Blank uses the image linked to Roughness/Metallic in the shader nodes',
                subtype='FILE_PATH',
                )

    NormalFilepath : StringProperty(
                name = 'Normal Texture',
                description = 'PBR only: tangent space normal map. Blank uses the image linked to a Normal Map node in the shader nodes',
                subtype='FILE_PATH',
                )


LightingOptions = { "NORMAL":-5,
                    "SPECULAR25":-6,
                    "SPECULAR750":-7,
                    "FULLBRIGHT":-8,
                    "HALFBRIGHT":-11,
                    "DARK":-12,
                    "CRUCIFORM":-9,
                    "EMISSIVE":-5
                  }

class msts_scene_props(bpy.types.PropertyGroup):
    # these properties appear in the file export dialog

    SFilepath : StringProperty( default = "" )

    RetainNames : BoolProperty(name='Retain Names', description = 'Disables object merging optimizations', default = False )


    UseDDS : BoolProperty(name='Use DDS', description = 'Export Texture type as DDS instead of ACE', default = False )

    CopyTextures : BoolProperty(name='Copy Textures', description = 'Copy referenced ACE/DDS texture files beside the exported S file when available', default = False )

    WriteExportInfo : BoolProperty(name='Write Export Info', description = 'Write OpenRails/MSTS bounding box and export summary sidecar files beside the exported S file', default = True )

    CompressShape : BoolProperty(name='Compress S File', description = 'Write the S file compressed in MSTS binary form (SIMISA@F, like the original MSTS shapes, FFEDIT compress or ORZIP binary). Much smaller, but not readable in a text editor (export again with this off, or convert it with ORZIP). The .sd file is never compressed', default = False )

'''
This code converts from Blender data structures to MSTS data structures
from here down to the Library section, the code uses blender coordinate system unless specified as MSTS
'''

#####################################
def GetFileNameNoExtension( filepath ):  # eg filePath = '//textures\\redtile.tga'
    s = filepath.replace( '\\','/' )       # s = '//textures/redtile.tga'
    parts = s.split( '/' )              # parts = ['','','textures','redtile.tga']
    lastPart = parts[ len(parts)-1 ]        # lastPart = 'redtile.tga'
    noextension = os.path.splitext( lastPart )[0]   # noextension = 'redtile'
    return noextension

#####################################
# convert to path relative to this blend file if possible
# otherwise just return filepath
def TryGetRelPath( filepath ):

    try:
        return bpy.path.relpath( filepath )
    except:
        return filepath



#####################################
# specifies how normals are to be calculated
class Normals:          # passed to AddFaceToSubObject to request special handling of normals
        Face = 0        # flat normals
        Smooth = 1      # smoothed ( can be overriden per face )
        Out = 3         # normals radiate out from center of model   Mesh or Material Property:  NORMALS = OUT
        Up = 4          # all normals face up   Mesh or Material Property:  NORMALS = UP
        Fillet = 5      # bevels are modified to appear rounded  Mesh or Material Property: NORMALS = FILLET
        OutX = 6        # normals radiate out to the left and right along objects x=0,z=-4 axis


#####################################
# given a blender property override like NORMALS = UP, and an initialNormal,
# return the normal state after the override is applied
# propertyString represents eg "UP"
# initialNormal eg Normals.Face
def GetNormalsOverride( propertyString, initialNormal ):
        if propertyString == 'UP':
            return Normals.Up
        elif propertyString == 'OUT':
            return Normals.Out
        elif propertyString == 'FILLET':
            return Normals.Fillet
        elif propertyString == "OUTX":
            return Normals.OutX
        return initialNormal



#####################################
def iShaderAdd( shaderName ):

    if shaderName in ExportShape.Shaders:
        iShader = ExportShape.Shaders.index(shaderName)
    else:
        iShader = len( ExportShape.Shaders )
        ExportShape.Shaders.append( shaderName )
    return iShader


#####################################
# PBR shapes: classic shaders first, then PbrTexDiff, BlendAPbrTexDiff ( see PbrShaderOrder )
def OrderPbrShaders():

    ordered, remap = PbrShaderOrder( ExportShape.Shaders )
    if ordered == ExportShape.Shaders:
        return
    ExportShape.Shaders = ordered
    for eachPrimState in ExportShape.PrimStates:
        eachPrimState.iShader = remap[eachPrimState.iShader]


#####################################
def iFilterAdd( filterName ):

    if filterName in ExportShape.Filters:
        iFilter = ExportShape.Filters.index( filterName )
    else:
        iFilter = len( ExportShape.Filters )
        ExportShape.Filters.append( filterName )
    return iFilter


#####################################
# imageName is in msts format, eg unionstop.ace
def iImageAdd( imageName ):

    if imageName==None or imageName == '':
        imageName = 'blank'
    imageName = ExportImageFileName( imageName )

    for iImage in range(0, len( ExportShape.Images)):
        if ExportShape.Images[iImage] == imageName:
            return iImage

    iImage = len( ExportShape.Images)
    ExportShape.Images.append( imageName)
    return iImage


#####################################
def ExportImageFileName( imageName ):

    if imageName == None or imageName == '':
        return 'blank'
    if UseDDS == False:
        return imageName + '.ace'
    else:
        return imageName + '.dds'


#####################################
def iTextureAdd( imageName, mipMapLODBias ):   # creates both texture and image entries

    iImage = iImageAdd( imageName )

    for iTexture in range( 0, len( ExportShape.Textures)):
        texture = ExportShape.Textures[iTexture]
        if texture.iImage == iImage and texture.MipMapLODBias == mipMapLODBias:
            return iTexture

    iTexture = len( ExportShape.Textures )
    newTexture = Texture()
    newTexture.iImage = iImage
    newTexture.iFilter = iFilterAdd( 'MipLinear' )
    newTexture.MipMapLODBias = mipMapLODBias
    ExportShape.Textures.append( newTexture )
    return iTexture

#####################################
def UVOpsMatch( opsList,  specifierList ):       # specifiers is a list ( operation, textureAddressMode ) pairs

    if len( opsList ) != len( specifierList ):
        return False
    for i in range( 0, len( opsList ) ):
        eachUVOp = opsList[i]
        operation = specifierList[i][0]
        if eachUVOp.__class__ != operation: return False
        if operation == UVOpCopy and eachUVOp.TextureAddressMode != specifierList[i][1]: return False
        elif operation == UVOpReflectMapFull: continue
    return True

#####################################
def iLightConfigAdd( uvops ):    # it a list of   ( operation, textureAddressMode ) pairs

    # see if its already set up
    for i in range( 0, len( ExportShape.LightConfigs ) ):
        if UVOpsMatch( ExportShape.LightConfigs[i].UVOps, uvops ):
                return i

    # no, so create it
    i = len( ExportShape.LightConfigs )
    newLightConfig = LightConfig()
    for eachop in uvops:
        if eachop[0] == UVOpCopy:
            newUVOp = UVOpCopy()
            newUVOp.TextureAddressMode = eachop[1]
        elif eachop[0] == UVOpReflectMapFull:
            newUVOp = UVOpReflectMapFull()
        else:
            raise Exception( "PROGRAM ERROR: UNDEFINED UV OPERATION" )
        newLightConfig.UVOps.append( newUVOp )
    ExportShape.LightConfigs.append( newLightConfig )
    return i

#####################################
# UV map used for export: 'UVMap' when present ( unchanged behavior ), else the
# render UV map, else the first one; None when the mesh has no UV maps
def ChooseUVLayerName( layerNames, activeRenderName ):

    if 'UVMap' in layerNames:
        return 'UVMap'
    if activeRenderName in layerNames:
        return activeRenderName
    if len( layerNames ) > 0:
        return layerNames[0]
    return None

#####################################
def iColorAdd( color ):   # a r g b
    global UniqueColors
    return UniqueColors.IndexOf( color )

#####################################
def iLightMaterialAdd( lm ):  # diff, amb, spec, emmisive, power
    global UniqueLightMaterials
    return UniqueLightMaterials.IndexOf( lm )


#####################################
def iVertexStateAdd( flags, iMatrix, iLightMaterial, iLightConfig ):
    i = len( ExportShape.VertexStates )  # use the last correct entry - earlier ones will have a full vtx_set
    while i > 0:
        i -= 1
        eachVertexState = ExportShape.VertexStates[i]
        if eachVertexState.Flags == flags \
          and eachVertexState.iMatrix == iMatrix \
          and eachVertexState.iLightMaterial == iLightMaterial \
          and eachVertexState.iLightConfig == iLightConfig:
            # we found one
            return i
    # we didn't find it, so add it and add a corresponding vertex set to every sub_object
    i = len( ExportShape.VertexStates )
    newVertexState = VertexState()
    newVertexState.Flags = flags
    newVertexState.iMatrix = iMatrix
    newVertexState.iLightMaterial = iLightMaterial
    newVertexState.iLightConfig = iLightConfig
    ExportShape.VertexStates.append( newVertexState )
    # every vertex_state needs a matching vertex_set
    for lodControl in ExportShape.LodControls:
        for distanceLevel in lodControl.DistanceLevels:
            for subobject in distanceLevel.SubObjects:
                subobject.VertexSets.append( VertexSet() ) #Note: unused vertexSets are purged during write
    return i

#####################################
def MatchList( lista, listb ):

    if len(lista) != len(listb):
        return False
    for i in range( 0, len(lista) ):
        if lista[i] != listb[i]:
            return False
    return True

#####################################
def ColorWord( floats ):

    value = 0;
    for f in floats:
        value = value * 256
        value = value + round( f * 255 )
    return value

#####################################
def IsLinkedToBaseColor( imageNode ):

    for eachLink in imageNode.outputs['Color'].links:
        # a Normal Map or Separate Color node's input is also called 'Color'; that image is a
        # normal map or a packed ORM / channel texture, not the base color
        if eachLink.to_node.bl_idname in ( 'ShaderNodeNormalMap', 'ShaderNodeSeparateColor', 'ShaderNodeSeparateRGB' ):
            continue
        if eachLink.to_socket.name == 'Base Color' or \
           eachLink.to_socket.name == 'Color':
                return True

    return False

#####################################
# return a source image stem and source path, eg ('unionstop', '//textures/unionstop.tga')
def BaseColorImageDetailsFrom( material ):

    if material == None:
        return ( None, None )

    # if we specified a filepath in MSTS Material panel, use it
    if material.msts.BaseColorFilepath != '':
        return ( GetFileNameNoExtension( material.msts.BaseColorFilepath ), material.msts.BaseColorFilepath )

    # Otherwise, look for an image in the shader node tree linked to a Color or Base Color input
    if material.node_tree != None:
        for eachNode in material.node_tree.nodes:
            if eachNode.bl_idname == 'ShaderNodeTexImage':
                if eachNode.image != None and eachNode.image.source == 'FILE':
                    if IsLinkedToBaseColor( eachNode ):
                        return ( GetFileNameNoExtension( eachNode.image.filepath ), eachNode.image.filepath )

    return ( None, None )


#####################################
# return an msts/open rails image stem, eg unionstop
def BaseColorImageFrom( material ):

    imageName, sourcePath = BaseColorImageDetailsFrom( material )
    return imageName


#####################################
# PBR materials ( Open Rails only )
#
# An S file PBR primitive state uses the shader PbrTexDiff ( opaque or alpha
# tested ) or BlendAPbrTexDiff ( alpha blended ) and tex_idxs with always three
# entries: base color, ORM ( occlusion red, roughness green, metallic blue,
# as in glTF ), normal. A missing texture is -1. The layout follows GOKU's
# TSRE/Shape Viewer excerpt:
#     shader_names ( 3  TexDiff  PbrTexDiff  BlendAPbrTexDiff )
#     prim_state Body_Pbr ( 00000000 1
#         tex_idxs ( 3 0 1 2 ) 0 0 0 0 1 )
# so PBR prim states are named <material>_Pbr, classic shaders come first in
# shader_names followed by PbrTexDiff and BlendAPbrTexDiff, and the z bias is
# written as 0. The factors have no place in the S file, so they go in the sidecar
# <shape>.s.tsre.json, keyed by prim_state name, or by index when the name is
# not unique. MSTS and Open Rails never read the sidecar.
#
# The helpers from PbrShaderName to BuildPbrSidecar are plain Python ( no bpy )
# so they can be unit tested outside Blender.

PbrShaderNames = { 'OPAQUE': 'PbrTexDiff',
                   'CLIP': 'PbrTexDiff',
                   'ALPHA': 'BlendAPbrTexDiff',
                   'ALPHA_SORT': 'BlendAPbrTexDiff' }

PbrSidecarSuffix = '.tsre.json'


#####################################
def PbrShaderName( transparency ):

    return PbrShaderNames.get( transparency, 'PbrTexDiff' )


#####################################
# iTextures for a PBR prim state: always base, ORM, normal; None or -1 = missing
def PbrTexIdxs( iBase, iOrm, iNormal ):

    return [ -1 if i == None else i for i in ( iBase, iOrm, iNormal ) ]


#####################################
# PBR prim state name: <material>_Pbr ( Body or Body_PBR -> Body_Pbr )
def PbrPrimStateLabel( materialName ):

    name = materialName.replace( '.', '_' ).replace( ' ', '_' )
    if name.lower().endswith( '_pbr' ):
        name = name[:-4]
    if name == '':
        name = 'Material'
    return name + '_Pbr'


#####################################
# shader_names order with PBR shaders: classic shaders first ( in their order ),
# then PbrTexDiff, then BlendAPbrTexDiff. Returns ( new names, old index -> new index );
# a shape without PBR shaders keeps its order.
def PbrShaderOrder( shaders ):

    pbrOrder = [ 'PbrTexDiff', 'BlendAPbrTexDiff' ]
    ordered = [ s for s in shaders if s not in pbrOrder ] + [ s for s in pbrOrder if s in shaders ]
    remap = [ ordered.index( s ) for s in shaders ]
    return ordered, remap


#####################################
# primStates = list of ( label, factors ); factors None for classic prim states
# returns { 'materials': { key: factors } } with only the PBR prim states
def BuildPbrSidecar( primStates ):

    labelCounts = {}
    for label, factors in primStates:
        labelCounts[label] = labelCounts.get( label, 0 ) + 1

    materials = {}
    for i, ( label, factors ) in enumerate( primStates ):
        if factors == None:
            continue
        key = label if label != '' and labelCounts[label] == 1 else str( i )
        entry = { "prim_state_index": i, "prim_state_name": label }
        entry.update( factors )
        materials[key] = entry
    return { "materials": materials }


#####################################
def PbrSidecarPath( MSTSFilePath ):

    return MSTSFilePath + PbrSidecarSuffix


#####################################
# .SD file PBR factors ( GOKU's TSRE draft ), one line per material in the shape ( ... ) block:
#   ESD_TSREMaterial ( texture r g b a metalness roughness normal occlusion clearcoat clearcoatRoughness transmission )
# texture = the base color texture file name as referenced in the S file. Values are positional;
# a line is written only for a material that differs from the defaults, and stops after the last
# value that differs. Metalness / roughness default to 1 1 with an ORM texture ( multipliers ),
# else 0 0.5 ( the values themselves ). Open Rails skips the unknown token.

TsreMaterialToken = 'ESD_TSREMaterial'


#####################################
def SdPath( MSTSFilePath ):

    return os.path.splitext( MSTSFilePath )[0] + '.sd'


#####################################
# positional ESD_TSREMaterial values for one PBR material; [] when everything is default
def TsreMaterialValues( factors, hasOrm ):

    base = factors.get( "base_color_factor", [ 1.0, 1.0, 1.0, 1.0 ] )
    values = list( base[0:4] ) + [
        factors.get( "metallic_factor", 1.0 if hasOrm else 0.0 ),
        factors.get( "roughness_factor", 1.0 if hasOrm else 0.5 ),
        factors.get( "normal_scale", 1.0 ),
        factors.get( "occlusion_strength", 1.0 ),
        factors.get( "clearcoat_factor", 0.0 ),
        factors.get( "clearcoat_roughness_factor", 0.0 ),
        factors.get( "transmission_factor", 0.0 ) ]
    defaults = [ 1.0, 1.0, 1.0, 1.0, 1.0 if hasOrm else 0.0, 1.0 if hasOrm else 0.5, 1.0, 1.0, 0.0, 0.0, 0.0 ]
    last = -1
    for i in range( len( values ) ):
        if abs( float( values[i] ) - defaults[i] ) > 1e-6:
            last = i
    return [ float( v ) for v in values[0:last + 1] ]


#####################################
def TsreMaterialLine( textureName, values ):

    if re.search( r'\s', textureName ):
        textureName = '"' + textureName + '"'
    return TsreMaterialToken + ' ( ' + ' '.join( [ textureName ] + [ '{0:.6g}'.format( v ) for v in values ] ) + ' )'


#####################################
# entries = list of ( base texture name, factors, hasOrm ) for the PBR prim states, in prim state order.
# The .SD keys materials by texture, so the first prim state using a texture wins.
# Returns ( lines, warnings ).
def BuildTsreMaterialLines( entries ):

    lines = []
    warnings = []
    seen = {}
    for textureName, factors, hasOrm in entries:
        values = TsreMaterialValues( factors, hasOrm )
        if textureName in seen:
            if seen[textureName] != values:
                warnings.append( "PBR materials using texture " + textureName + " have different factors; " +
                                 "the .sd file keeps only the first ( " + TsreMaterialToken + " is keyed by texture )" )
            continue
        seen[textureName] = values
        if len( values ) > 0:
            lines.append( TsreMaterialLine( textureName, values ) )
    return lines, warnings


#####################################
# new .SD text with the ESD_TSREMaterial lines replaced, everything else kept.
# existing = current .SD text or None; returns None when the file should not be written
# ( no existing file and no PBR, or nothing changed ).
def MergeSdText( existing, shapeFileName, lines, usesPbr ):

    if existing == None:
        if not usesPbr:
            return None
        text = 'SIMISA@@@@@@@@@@JINX0t1t______\r\n\r\nshape ( ' + shapeFileName + '\r\n' \
               + '\tESD_Detail_Level ( 0 )\r\n' \
               + '\tESD_Alternative_Texture ( 0 )\r\n'
        for eachLine in lines:
            text += '\t' + eachLine + '\r\n'
        return text + ')\r\n'

    newline = '\r\n' if '\r\n' in existing else '\n'
    indentMatch = re.search( r'^([ \t]+)ESD_', existing, re.M )
    indent = indentMatch.group( 1 ) if indentMatch else '\t'
    text = re.sub( r'^[ \t]*' + TsreMaterialToken + r'\b[^\r\n]*(\r?\n)?', '', existing, flags = re.M )
    if len( lines ) > 0:
        close = text.rfind( ')' )
        if close < 0:
            return None
        lineStart = text.rfind( '\n', 0, close ) + 1
        block = ''.join( indent + eachLine + newline for eachLine in lines )
        if text[lineStart:close].strip() == '':
            text = text[:lineStart] + block + text[lineStart:]
        else:
            text = text[:close] + newline + block + text[close:]
    if text == existing:
        return None
    return text


#####################################
# pbrMaterials = { material name: ( hasOrm, hasNormal ) }
def PbrExportWarnings( pbrMaterials, useDDS ):

    warnings = []
    if len( pbrMaterials ) == 0:
        return warnings
    warnings.append( "Open Rails only: PBR material(s) " + ', '.join( sorted( pbrMaterials.keys() ) ) +
                     " use the PbrTexDiff / BlendAPbrTexDiff shaders; MSTS cannot display this shape correctly" )
    for name in sorted( pbrMaterials.keys() ):
        hasOrm, hasNormal = pbrMaterials[name]
        if not hasOrm and not hasNormal:
            warnings.append( "PBR material " + name + " has no ORM or normal texture; only the base color and factors are used" )
    if not useDDS:
        warnings.append( "PBR textures are referenced as .ace; Use DDS is recommended for ORM and normal maps" )
    return warnings


#####################################
# merge the PBR materials into an existing sidecar, keeping any other TSRE keys;
# returns None when nothing should be written ( no PBR and nothing else to keep )
def MergePbrSidecar( existing, pbrSidecar ):

    merged = dict( existing ) if isinstance( existing, dict ) else {}
    if len( pbrSidecar["materials"] ) > 0:
        merged["materials"] = pbrSidecar["materials"]
    else:
        merged.pop( "materials", None )
    if len( merged ) == 0:
        return None
    return merged


#####################################
def ImageNodeLinkedSockets( imageNode ):
    # names of the sockets fed by this image, directly or through a Separate Color / RGB node,
    # plus the node types the image feeds directly

    socketNames = set()
    nodeTypes = set()
    for eachLink in imageNode.outputs['Color'].links:
        toNode = eachLink.to_node
        nodeTypes.add( toNode.bl_idname )
        socketNames.add( eachLink.to_socket.name )
        if toNode.bl_idname in ( 'ShaderNodeSeparateColor', 'ShaderNodeSeparateRGB' ):
            for eachOutput in toNode.outputs:
                for eachSeparateLink in eachOutput.links:
                    socketNames.add( eachSeparateLink.to_socket.name )
    return socketNames, nodeTypes


#####################################
# find the image for a PBR slot: the material panel path first, then the shader nodes
def PbrImageDetailsFrom( material, overridePath, isMatch ):

    if material == None:
        return ( None, None )

    if overridePath != '':
        return ( GetFileNameNoExtension( overridePath ), overridePath )

    if material.node_tree != None:
        for eachNode in material.node_tree.nodes:
            if eachNode.bl_idname == 'ShaderNodeTexImage':
                if eachNode.image != None and eachNode.image.source == 'FILE':
                    socketNames, nodeTypes = ImageNodeLinkedSockets( eachNode )
                    if isMatch( socketNames, nodeTypes ):
                        return ( GetFileNameNoExtension( eachNode.image.filepath ), eachNode.image.filepath )

    return ( None, None )


#####################################
def OrmImageDetailsFrom( material ):

    return PbrImageDetailsFrom( material, material.msts.OrmFilepath,
        lambda sockets, nodeTypes: 'Roughness' in sockets or 'Metallic' in sockets )


#####################################
def NormalImageDetailsFrom( material ):

    return PbrImageDetailsFrom( material, material.msts.NormalFilepath,
        lambda sockets, nodeTypes: 'ShaderNodeNormalMap' in nodeTypes )


#####################################
def PrincipledBsdfFrom( material ):

    if material == None or material.node_tree == None:
        return None
    for eachNode in material.node_tree.nodes:
        if eachNode.bl_idname == 'ShaderNodeBsdfPrincipled':
            return eachNode
    return None


#####################################
# PBR factors ( glTF names ) from the material's Principled BSDF; defaults when there is none.
# A socket driven by a texture gets factor 1 so the texture value is used as is.
def PbrFactorsFrom( material, hasOrm ):

    factors = {
        "base_color_factor": [ 1.0, 1.0, 1.0, 1.0 ],
        "metallic_factor": 1.0 if hasOrm else 0.0,
        "roughness_factor": 1.0 if hasOrm else 0.5,
        "normal_scale": 1.0,
        "occlusion_strength": 1.0,
        "emissive_factor": [ 0.0, 0.0, 0.0 ],
        "clearcoat_factor": 0.0,
        "clearcoat_roughness_factor": 0.0,
        "transmission_factor": 0.0,
    }

    bsdf = PrincipledBsdfFrom( material )
    if bsdf == None:
        return factors

    def socket( names ):
        for name in names:
            each = bsdf.inputs.get( name )
            if each != None:
                return each
        return None

    def rounded( value ):
        return round( float( value ), 6 )

    baseColor = socket( [ 'Base Color' ] )
    if baseColor != None and not baseColor.is_linked:
        factors["base_color_factor"][0:3] = [ rounded( c ) for c in baseColor.default_value[0:3] ]
    alpha = socket( [ 'Alpha' ] )
    if alpha != None and not alpha.is_linked:
        factors["base_color_factor"][3] = rounded( alpha.default_value )

    metallic = socket( [ 'Metallic' ] )
    if metallic != None and not metallic.is_linked:
        factors["metallic_factor"] = rounded( metallic.default_value )
    roughness = socket( [ 'Roughness' ] )
    if roughness != None and not roughness.is_linked:
        factors["roughness_factor"] = rounded( roughness.default_value )

    normal = socket( [ 'Normal' ] )
    if normal != None and normal.is_linked:
        normalNode = normal.links[0].from_node
        if normalNode.bl_idname == 'ShaderNodeNormalMap':
            strength = normalNode.inputs.get( 'Strength' )
            if strength != None and not strength.is_linked:
                factors["normal_scale"] = rounded( strength.default_value )

    emission = socket( [ 'Emission Color', 'Emission' ] )
    emissionStrength = socket( [ 'Emission Strength' ] )
    if emission != None and not emission.is_linked:
        strength = 1.0
        if emissionStrength != None and not emissionStrength.is_linked:
            strength = emissionStrength.default_value
        factors["emissive_factor"] = [ rounded( c * strength ) for c in emission.default_value[0:3] ]

    # clearcoat ( Blender 4+: Coat, older: Clearcoat ); its roughness only matters with a coat
    coat = socket( [ 'Coat Weight', 'Clearcoat' ] )
    coatRoughness = socket( [ 'Coat Roughness', 'Clearcoat Roughness' ] )
    if coat != None and not coat.is_linked and coat.default_value > 0.0:
        factors["clearcoat_factor"] = rounded( coat.default_value )
        if coatRoughness != None and not coatRoughness.is_linked:
            factors["clearcoat_roughness_factor"] = rounded( coatRoughness.default_value )
    transmission = socket( [ 'Transmission Weight', 'Transmission' ] )
    if transmission != None and not transmission.is_linked:
        factors["transmission_factor"] = rounded( transmission.default_value )

    return factors


#####################################
def RegisterTextureCopyCandidate( imageName, sourcePath ):

    if imageName == None or imageName == '' or imageName == 'blank':
        return
    if sourcePath == None or sourcePath == '':
        return

    exportedImageName = ExportImageFileName( imageName )
    ExportTextureSources.setdefault( exportedImageName, sourcePath )


#####################################
def TextureCopyCandidates( exportedImageName, sourcePath ):

    candidates = []
    requiredExtension = os.path.splitext( exportedImageName )[1]
    sourceAbsPath = bpy.path.abspath( sourcePath )

    if sourceAbsPath != '':
        candidates.append( sourceAbsPath )
        sourceRoot, sourceExtension = os.path.splitext( sourceAbsPath )
        if sourceExtension.lower() != requiredExtension.lower():
            candidates.append( sourceRoot + requiredExtension )
        sourceFolder = os.path.dirname( sourceAbsPath )
        if sourceFolder != '':
            candidates.append( os.path.join( sourceFolder, exportedImageName ) )

    blendFilePath = getattr( bpy.data, 'filepath', '' )
    if blendFilePath != '':
        blendFolder = os.path.dirname( bpy.path.abspath( blendFilePath ) )
        candidates.append( os.path.join( blendFolder, exportedImageName ) )
        candidates.append( os.path.join( blendFolder, 'textures', exportedImageName ) )

    uniqueCandidates = []
    seen = set()
    for eachCandidate in candidates:
        normalized = os.path.normcase( os.path.abspath( eachCandidate ) )
        if normalized not in seen:
            seen.add( normalized )
            uniqueCandidates.append( eachCandidate )
    return uniqueCandidates


#####################################
def FindTextureCopySource( exportedImageName, sourcePath ):

    requiredExtension = os.path.splitext( exportedImageName )[1]
    for eachCandidate in TextureCopyCandidates( exportedImageName, sourcePath ):
        if os.path.isfile( eachCandidate ):
            if os.path.splitext( eachCandidate )[1].lower() == requiredExtension.lower():
                return ( eachCandidate, exportedImageName )

    sourceAbsPath = bpy.path.abspath( sourcePath )
    if sourceAbsPath != '' and os.path.isfile( sourceAbsPath ):
        return ( sourceAbsPath, os.path.basename( sourceAbsPath ) )

    return ( None, exportedImageName )


#####################################
def CopyReferencedTextures( MSTSFilePath ):

    if not CopyTextures:
        return

    exportFolder = os.path.dirname( os.path.abspath( MSTSFilePath ) )
    if exportFolder == '':
        exportFolder = os.getcwd()

    copiedCount = 0
    skippedCount = 0
    missingCount = 0
    conflictCount = 0

    print()
    print( "TEXTURES:" )

    for exportedImageName in sorted( ExportTextureSources.keys() ):
        sourcePath = ExportTextureSources[exportedImageName]
        sourceFile, destinationName = FindTextureCopySource( exportedImageName, sourcePath )
        destinationFile = os.path.join( exportFolder, destinationName )

        if sourceFile == None:
            missingCount += 1
            print( "   MISSING", exportedImageName, "or source texture from", sourcePath )
            continue

        if os.path.exists( destinationFile ):
            try:
                if os.path.samefile( sourceFile, destinationFile ):
                    skippedCount += 1
                    print( "   SKIP", exportedImageName, "already in export folder" )
                    continue
            except OSError:
                pass
            if filecmp.cmp( sourceFile, destinationFile, shallow = False ):
                skippedCount += 1
                print( "   SKIP", exportedImageName, "already exists" )
            else:
                conflictCount += 1
                print( "   WARNING", exportedImageName, "already exists and is different; not overwritten" )
            continue

        shutil.copy2( sourceFile, destinationFile )
        copiedCount += 1
        print( "   COPY", sourceFile, "->", destinationFile )

    print( "   Copied", copiedCount, "Skipped", skippedCount, "Missing", missingCount, "Conflicts", conflictCount )


#####################################
def MSTSVectorFromBlender( vector ):

    return ( vector.x, vector.z, vector.y )


#####################################
def ExportBoundsInfo( ):

    minX = LowerBound.x
    maxX = UpperBound.x
    minY = LowerBound.z
    maxY = UpperBound.z
    minZ = LowerBound.y
    maxZ = UpperBound.y

    return {
        "min_x": minX,
        "max_x": maxX,
        "min_y": minY,
        "max_y": maxY,
        "min_z": minZ,
        "max_z": maxZ,
        "width": maxX - minX,
        "height": maxY - minY,
        "length": maxZ - minZ,
    }


#####################################
def ExportLodSummaries( ):

    lodSummaries = []
    for lodControl in ExportShape.LodControls:
        for distanceLevel in lodControl.DistanceLevels:
            triangleCount = 0
            primitiveCount = 0
            for eachSubObject in distanceLevel.SubObjects:
                for primitive in eachSubObject.Primitives:
                    if len( primitive.Triangles ) > 0:
                        primitiveCount += 1
                        triangleCount += len( primitive.Triangles )
            lodSummaries.append( {
                "selection": distanceLevel.Selection,
                "triangles": triangleCount,
                "draw_calls": primitiveCount,
            } )
    return lodSummaries


#####################################
# Running gear and marker report ( export info schema_version 2 )
#
# The helpers from ExportInfoBaseName to SummarizeRunningGear are plain
# Python ( no bpy ) so they can be unit tested outside Blender. They work on
# simple records in OpenRails/MSTS coordinates: x = width, y = up, z = forward.
#
#   record = { 'name', 'type', 'ancestors' (nearest parent first),
#              'origin' (x,y,z), 'bounds' (minx,maxx,miny,maxy,minz,maxz) or None }
#
# Modelers mark coupler strike points ( pulling face of the closed knuckle,
# on the centerline, at coupler height ) with Blender EMPTY objects named
# COUPLER_F and COUPLER_R. EMPTY objects never produce shape geometry.

CouplerMarkerAliases = {
    'COUPLER_F': 'COUPLER_F',
    'COUPLER_FRONT': 'COUPLER_F',
    'COUPLER_R': 'COUPLER_R',
    'COUPLER_REAR': 'COUPLER_R',
}

AARCouplerHeightMeters = 0.8763    # 34.5 in nominal, top of rail to coupler centerline

ExportInfoFeaturePrefixes = (
    ( 'WIPER', 'wiper' ),
    ( 'DOOR_', 'door' ),
    ( 'MIRROR', 'mirror' ),
    ( 'LEFTWINDOW', 'window' ),
    ( 'RIGHTWINDOW', 'window' ),
    ( 'UNLOADINGPARTS', 'unloading' ),
    ( 'ORTSBELL', 'bell' ),
    ( 'ORTSITEM', 'ortsitem' ),
    ( 'ORTSBRAKECYLINDER', 'brake_rigging' ),
    ( 'ORTSBRAKERIGGING', 'brake_rigging' ),
    ( 'ORTSHANDBRAKE', 'handbrake' ),
)


#####################################
def ExportInfoBaseName( name ):
    # strip Blender duplicate suffixes ( WHEELS11.001 -> WHEELS11 ) so the same
    # part copied or linked into several LOD collections is counted once
    return re.sub( r'\.\d{3,}$', '', name )


#####################################
def ExportInfoPartKind( name ):

    upper = ExportInfoBaseName( name ).upper()
    if upper.startswith( 'BOGIE' ):
        return 'bogie'
    if upper.startswith( 'WHEELS' ):
        return 'wheelset'
    if 'PANTO' in upper:
        for pantographNumber in ( '1','2','3','4' ):
            if pantographNumber in upper:
                return 'pantograph'
        return None
    for prefix, kind in ExportInfoFeaturePrefixes:
        if upper.startswith( prefix ):
            return kind
    return None


#####################################
def ExportInfoBoundsDict( bounds ):

    if bounds == None:
        return None
    minX, maxX, minY, maxY, minZ, maxZ = bounds
    return {
        "min_x": minX, "max_x": maxX,
        "min_y": minY, "max_y": maxY,
        "min_z": minZ, "max_z": maxZ,
    }


#####################################
def SummarizeRunningGear( partRecords, markerRecords ):

    warnings = []
    parts = []
    partsByName = {}

    for record in sorted( partRecords, key = lambda r: r['name'] ):
        kind = ExportInfoPartKind( record['name'] )
        if kind == None:
            continue
        baseName = ExportInfoBaseName( record['name'] ).upper()
        ancestors = [ ExportInfoBaseName( a ).upper() for a in record.get( 'ancestors', [] ) ]

        # a WHEELS child of another WHEELS object ( eg WHEELS11.detail ) is part of
        # that wheelset, not another axle; likewise for nested BOGIE parts
        if kind == 'wheelset' and any( a.startswith( 'WHEELS' ) for a in ancestors ):
            continue
        if kind == 'bogie' and any( a.startswith( 'BOGIE' ) for a in ancestors ):
            continue

        if baseName in partsByName:
            firstPart = partsByName[baseName]
            firstPart['copies'] += 1
            drift = max( abs( a - b ) for a, b in zip( firstPart['origin'], record['origin'] ) )
            if drift > 0.01:
                warnings.append( "%s copies are %.3f m apart; first copy ( %s ) used" % ( baseName, drift, firstPart['blender_name'] ) )
            continue

        bogieName = None
        for eachAncestor in ancestors:
            if eachAncestor.startswith( 'BOGIE' ):
                bogieName = eachAncestor
                break

        part = {
            "name": baseName,
            "blender_name": record['name'],
            "kind": kind,
            "parent": ancestors[0] if ancestors else None,
            "bogie": bogieName,
            "origin": [ record['origin'][0], record['origin'][1], record['origin'][2] ],
            "bounds": ExportInfoBoundsDict( record.get( 'bounds' ) ),
            "copies": 1,
        }
        if kind == 'wheelset':
            # the wheelset origin is the axle centre ( required for rotation ), and
            # y = 0 is top of rail, so origin height is the tread radius;
            # half the mesh height includes the flange
            part['radius_from_origin_m'] = record['origin'][1]
            if record.get( 'bounds' ) != None:
                part['radius_from_bounds_m'] = ( record['bounds'][3] - record['bounds'][2] ) / 2.0
        partsByName[baseName] = part
        parts.append( part )

    wheelsets = [ p for p in parts if p['kind'] == 'wheelset' ]
    bogies = [ p for p in parts if p['kind'] == 'bogie' ]

    # group wheelsets by bogie; wheelsets without a bogie ancestor are body mounted
    groups = {}
    for eachWheelset in wheelsets:
        groups.setdefault( eachWheelset['bogie'] or 'BODY', [] ).append( eachWheelset )
    for eachBogie in bogies:
        groups.setdefault( eachBogie['name'], [] )

    axlesPerGroup = {}
    for groupName in sorted( groups ):
        axlesPerGroup[groupName] = len( groups[groupName] )
        if groupName != 'BODY' and len( groups[groupName] ) == 0:
            warnings.append( groupName + " has no WHEELS parented to it" )

    if bogies and 'BODY' in groups:
        warnings.append( "WHEELS without a BOGIE parent on a car with bogies: " +
                         ', '.join( w['name'] for w in groups['BODY'] ) +
                         " ( fine for steam drivers / carrying wheels )" )

    # wheel radius: prefer axle-centre height, fall back to half mesh height
    wheelRadius = None
    wheelRadiusSource = None
    radii = []
    for eachWheelset in wheelsets:
        fromOrigin = eachWheelset['radius_from_origin_m']
        if 0.15 <= fromOrigin <= 1.5:
            radii.append( fromOrigin )
            eachWheelset['radius_m'] = fromOrigin
            eachWheelset['radius_source'] = 'axle_centre_height'
        elif 'radius_from_bounds_m' in eachWheelset:
            radii.append( eachWheelset['radius_from_bounds_m'] )
            eachWheelset['radius_m'] = eachWheelset['radius_from_bounds_m']
            eachWheelset['radius_source'] = 'mesh_height'
            warnings.append( "%s origin is %.3f m above rail; radius taken from mesh height ( check wheelset origin / rail height )" % ( eachWheelset['name'], fromOrigin ) )
    if radii:
        primary = groups.get( bogies[0]['name'] ) if bogies else None
        primaryWheelsets = [ w for w in ( primary or wheelsets ) if 'radius_m' in w ]
        if not primaryWheelsets:
            primaryWheelsets = [ w for w in wheelsets if 'radius_m' in w ]
        primaryWheelsets.sort( key = lambda w: w['radius_m'] )
        medianWheelset = primaryWheelsets[ len( primaryWheelsets ) // 2 ]
        wheelRadius = medianWheelset['radius_m']
        wheelRadiusSource = medianWheelset['radius_source']
    for groupName, groupWheelsets in groups.items():
        groupRadii = [ w['radius_m'] for w in groupWheelsets if 'radius_m' in w ]
        if groupName != 'BODY' and groupRadii and max( groupRadii ) - min( groupRadii ) > 0.005:
            warnings.append( groupName + " wheel radii differ by %.3f m" % ( max( groupRadii ) - min( groupRadii ) ) )

    # rigid wheelbase: longest axle spread inside one bogie ( or the body group
    # when there are no bogies; for steam this includes carrying wheels )
    rigidWheelbase = None
    for groupName, groupWheelsets in groups.items():
        if bogies and groupName == 'BODY':
            continue
        if len( groupWheelsets ) >= 2:
            zs = [ w['origin'][2] for w in groupWheelsets ]
            spread = max( zs ) - min( zs )
            if rigidWheelbase == None or spread > rigidWheelbase:
                rigidWheelbase = spread

    bogieCentre = None
    if len( bogies ) >= 2:
        zs = [ b['origin'][2] for b in bogies ]
        bogieCentre = max( zs ) - min( zs )

    features = {}
    for eachPart in parts:
        if eachPart['kind'] not in ( 'bogie', 'wheelset' ):
            features[eachPart['kind']] = features.get( eachPart['kind'], 0 ) + 1

    runningGear = {
        "axles": len( wheelsets ),
        "bogies": len( bogies ),
        "axles_per_group": axlesPerGroup,
        "body_axles": len( groups.get( 'BODY', [] ) ),
        "wheel_radius_m": wheelRadius,
        "wheel_radius_source": wheelRadiusSource,
        "rigid_wheelbase_m": rigidWheelbase,
        "bogie_centre_m": bogieCentre,
        "features": features,
    }
    if not wheelsets:
        warnings.append( "No WHEELS objects found; axle count unknown" )

    # coupler markers
    markers = {}
    for record in sorted( markerRecords, key = lambda r: r['name'] ):
        key = CouplerMarkerAliases.get( ExportInfoBaseName( record['name'] ).upper() )
        if key == None:
            continue
        if key in markers:
            warnings.append( "Duplicate %s marker '%s' ignored; using '%s'" % ( key, record['name'], markers[key]['blender_name'] ) )
            continue
        if record.get( 'type' ) != 'EMPTY':
            warnings.append( "%s is a %s object; use an EMPTY so it is not exported as geometry" % ( record['name'], record.get( 'type' ) ) )
        markers[key] = {
            "blender_name": record['name'],
            "type": record.get( 'type' ),
            "position": [ record['origin'][0], record['origin'][1], record['origin'][2] ],
        }

    couplers = None
    front = markers.get( 'COUPLER_F' )
    rear = markers.get( 'COUPLER_R' )
    if front and rear:
        fx, fy, fz = front['position']
        rx, ry, rz = rear['position']
        faceLength = fz - rz
        if faceLength <= 0:
            warnings.append( "COUPLER_F is behind COUPLER_R ( front is +Y in Blender ); markers may be swapped" )
            faceLength = abs( faceLength )
        couplerHeight = ( fy + ry ) / 2.0
        couplers = {
            "face_length_m": faceLength,
            "centre_offset_m": ( fz + rz ) / 2.0,
            "height_m": couplerHeight,
            "height_difference_m": fy - ry,
            "lateral_offset_m": max( abs( fx ), abs( rx ) ),
            "aar_nominal_height_m": AARCouplerHeightMeters,
        }
        if abs( couplers['centre_offset_m'] ) > 0.01:
            warnings.append( "Model is not centred between coupler faces ( offset %.3f m ); cars will gap/overlap in a consist" % couplers['centre_offset_m'] )
        if abs( couplers['height_difference_m'] ) > 0.01:
            warnings.append( "Front/rear coupler heights differ by %.3f m" % couplers['height_difference_m'] )
        if couplers['lateral_offset_m'] > 0.01:
            warnings.append( "Coupler marker is %.3f m off the centerline" % couplers['lateral_offset_m'] )
        if abs( couplerHeight - AARCouplerHeightMeters ) > 0.05:
            warnings.append( "Coupler height %.3f m differs from AAR nominal %.3f m ( ignore for non-AAR stock )" % ( couplerHeight, AARCouplerHeightMeters ) )
    elif front or rear:
        warnings.append( "Only one coupler marker found; add both COUPLER_F and COUPLER_R" )
    else:
        warnings.append( "No COUPLER_F / COUPLER_R empties; coupler face length must come from mesh bounds" )

    return {
        "running_gear": runningGear,
        "couplers": couplers,
        "markers": markers,
        "parts": parts,
        "warnings": warnings,
    }


#####################################
def ExportInfoRecordFromObject( blenderObject ):

    ancestors = []
    parentObject = blenderObject.parent
    while parentObject != None:
        ancestors.append( parentObject.name )
        parentObject = parentObject.parent

    origin = MSTSVectorFromBlender( blenderObject.matrix_world.translation )

    bounds = None
    if blenderObject.type == 'MESH':
        corners = [ blenderObject.matrix_world @ mathutils.Vector( corner ) for corner in blenderObject.bound_box ]
        xs = [ c.x for c in corners ]
        ys = [ c.z for c in corners ]   # OR y = Blender z
        zs = [ c.y for c in corners ]   # OR z = Blender y
        bounds = ( min( xs ), max( xs ), min( ys ), max( ys ), min( zs ), max( zs ) )

    return {
        'name': blenderObject.name,
        'type': blenderObject.type,
        'ancestors': ancestors,
        'origin': ( origin[0], origin[1], origin[2] ),
        'bounds': bounds,
    }


#####################################
def ExportRunningGearInfo( ):

    # parts: objects that are actually exported ( in a LOD collection )
    partRecords = []
    seenObjects = set()
    for eachLodCollection in LodCollections:
        for eachObject in eachLodCollection.all_objects:
            if eachObject.name in seenObjects:
                continue
            seenObjects.add( eachObject.name )
            if ExportInfoPartKind( eachObject.name ) != None:
                partRecords.append( ExportInfoRecordFromObject( eachObject ) )

    # markers: anywhere in the scene, they do not need to be in a LOD collection
    markerRecords = []
    for eachObject in bpy.context.scene.objects:
        if ExportInfoBaseName( eachObject.name ).upper() in CouplerMarkerAliases:
            markerRecords.append( ExportInfoRecordFromObject( eachObject ) )

    return SummarizeRunningGear( partRecords, markerRecords )


#####################################
def FormatOptionalMeters( value ):

    if value == None:
        return "n/a"
    return FormatMeters( value ) + "m"


#####################################
def FormatMeters( value ):

    return ( f"{value:.6f}" ).rstrip( '0' ).rstrip( '.' )


#####################################
# write <shape>.s.tsre.json with the PBR factors ( Open Rails only materials ).
# Always runs so a sidecar left from an earlier export or the Shape Viewer can't
# apply stale factors to renumbered prim states; other TSRE keys are kept.
def WritePbrSidecar( MSTSFilePath ):

    sidecarPath = PbrSidecarPath( MSTSFilePath )
    pbrSidecar = BuildPbrSidecar( [ ( ps.Label, ps.PbrFactors ) for ps in ExportShape.PrimStates ] )

    existing = None
    if os.path.isfile( sidecarPath ):
        try:
            with open( sidecarPath, 'r', encoding='utf-8' ) as sidecarFile:
                existing = json.load( sidecarFile )
        except ( OSError, ValueError ) as error:
            print( "    NOTE: existing", sidecarPath, "is not valid JSON and will be replaced:", error )

    merged = MergePbrSidecar( existing, pbrSidecar )

    if len( ExportPbrMaterials ) > 0 or os.path.isfile( sidecarPath ):
        print()
        print( "MATERIALS:" )
    if merged == None:
        if os.path.isfile( sidecarPath ):
            os.remove( sidecarPath )
            print( "    removed stale", sidecarPath, "( no PBR materials )" )
    else:
        with open( sidecarPath, 'w', encoding='utf-8', newline='\n' ) as sidecarFile:
            json.dump( merged, sidecarFile, indent=2 )
            sidecarFile.write( '\n' )
        print( "   ", sidecarPath, "(", len( pbrSidecar["materials"] ), "PBR prim states )" )

    for eachWarning in PbrExportWarnings( ExportPbrMaterials, UseDDS ):
        print( "    NOTE:", eachWarning )

    WritePbrSd( MSTSFilePath )


#####################################
# <shape>.sd with one ESD_TSREMaterial line per PBR material ( TSRE ). Made only when the shape
# uses PBR; an existing .sd keeps everything except its ESD_TSREMaterial lines, which are replaced
# ( or removed when the shape no longer uses PBR ).
def WritePbrSd( MSTSFilePath ):

    global ExportSdWarnings

    sdPath = SdPath( MSTSFilePath )
    usesPbr = len( ExportPbrMaterials ) > 0
    entries = []
    for eachPrimState in ExportShape.PrimStates:
        if eachPrimState.PbrFactors == None or len( eachPrimState.iTextures ) == 0 or eachPrimState.iTextures[0] < 0:
            continue
        textureName = ExportShape.Images[ ExportShape.Textures[ eachPrimState.iTextures[0] ].iImage ]
        hasOrm = len( eachPrimState.iTextures ) > 1 and eachPrimState.iTextures[1] >= 0
        entries.append( ( textureName, eachPrimState.PbrFactors, hasOrm ) )
    lines, warnings = BuildTsreMaterialLines( entries )
    ExportSdWarnings = ExportSdWarnings + warnings
    for eachWarning in warnings:
        print( "    NOTE:", eachWarning )

    existing = None
    encoding = 'utf-16'
    if os.path.isfile( sdPath ):
        with open( sdPath, 'rb' ) as sdFile:
            raw = sdFile.read()
        if raw[:2] in ( b'\xff\xfe', b'\xfe\xff' ):
            existing = raw.decode( 'utf-16' )
        else:
            encoding = 'latin-1'
            existing = raw.decode( 'latin-1' )
        if not re.search( r'\bshape\s*\(', existing, re.I ):
            if usesPbr:
                ExportSdWarnings.append( sdPath + " is not a text shape ( ... ) file; PBR factors not written to it" )
                print( "    NOTE:", ExportSdWarnings[-1] )
            return

    text = MergeSdText( existing, os.path.basename( MSTSFilePath ), lines, usesPbr )
    if text == None:
        if usesPbr:
            print( "   ", sdPath, "( unchanged,", len( lines ), TsreMaterialToken, "lines )" )
        return
    with open( sdPath, 'w', encoding = encoding, newline = '' ) as sdFile:
        sdFile.write( text )
    if usesPbr:
        print( "   ", sdPath, "(", len( lines ), TsreMaterialToken, "lines )" )
    else:
        print( "    removed", TsreMaterialToken, "lines from", sdPath, "( no PBR materials )" )


#####################################
def WriteExportInfoFiles( MSTSFilePath, volumeSphere ):

    if not WriteExportInfo:
        return

    basePath = os.path.splitext( MSTSFilePath )[0]
    jsonPath = basePath + '_export_info.json'
    textPath = basePath + '_export_info.txt'
    bounds = ExportBoundsInfo()
    lodSummaries = ExportLodSummaries()
    runningGearInfo = ExportRunningGearInfo()
    runningGear = runningGearInfo["running_gear"]
    couplers = runningGearInfo["couplers"]
    # running gear notes plus Open Rails only material notes ( printed by WritePbrSidecar )
    exportWarnings = runningGearInfo["warnings"] + PbrExportWarnings( ExportPbrMaterials, UseDDS ) + ExportSdWarnings

    exportInfo = {
        "schema": "msts_orts_export_info",
        "schema_version": 2,
        "shape_file": os.path.basename( MSTSFilePath ),
        "units": "meters",
        "coordinate_system": "OpenRails/MSTS",
        "axis_mapping": {
            "x": "width/right",
            "y": "height/up",
            "z": "length/forward",
            "source_blender_to_openrails": "(x, z, y)",
        },
        "bounds": bounds,
        "volume_sphere": {
            "center_x": volumeSphere.Vector[0],
            "center_y": volumeSphere.Vector[1],
            "center_z": volumeSphere.Vector[2],
            "radius": volumeSphere.Radius,
            "radius_includes_safety_margin": True,
        },
        "images": list( ExportShape.Images ),
        "lods": lodSummaries,
        "running_gear": runningGear,
        "couplers": couplers,
        "markers": runningGearInfo["markers"],
        "parts": runningGearInfo["parts"],
        "warnings": exportWarnings,
    }

    with open( jsonPath, 'w', encoding='utf-8' ) as jsonFile:
        json.dump( exportInfo, jsonFile, indent=2 )
        jsonFile.write( '\n' )

    lines = [
        "Full Bounding Box Info",
        "",
        "Coordinate System: OpenRails/MSTS",
        "Units: meters",
        "",
        "Width " + FormatMeters( bounds["width"] ) + "m",
        "Height " + FormatMeters( bounds["height"] ) + "m",
        "Length " + FormatMeters( bounds["length"] ) + "m",
        "",
        "Min X: " + FormatMeters( bounds["min_x"] ),
        "Max X: " + FormatMeters( bounds["max_x"] ),
        "Min Y: " + FormatMeters( bounds["min_y"] ),
        "Max Y: " + FormatMeters( bounds["max_y"] ),
        "Min Z: " + FormatMeters( bounds["min_z"] ),
        "Max Z: " + FormatMeters( bounds["max_z"] ),
        "",
        "LODs:",
    ]
    for lodSummary in lodSummaries:
        lines.append( "LOD " + str( lodSummary["selection"] ) + ": Triangles " + str( lodSummary["triangles"] ) + ", Draw Calls " + str( lodSummary["draw_calls"] ) )
    lines.extend( [ "", "Images:" ] )
    for eachImage in ExportShape.Images:
        lines.append( eachImage )

    lines.extend( [
        "",
        "Running Gear:",
        "Axles: " + str( runningGear["axles"] ),
        "Bogies: " + str( runningGear["bogies"] ),
    ] )
    for groupName, axleCount in runningGear["axles_per_group"].items():
        lines.append( "  " + groupName + ": " + str( axleCount ) + " axles" )
    lines.extend( [
        "Wheel Radius: " + FormatOptionalMeters( runningGear["wheel_radius_m"] ) +
            ( " ( from " + runningGear["wheel_radius_source"] + " )" if runningGear["wheel_radius_source"] else "" ),
        "Rigid Wheelbase: " + FormatOptionalMeters( runningGear["rigid_wheelbase_m"] ),
        "Bogie Centres: " + FormatOptionalMeters( runningGear["bogie_centre_m"] ),
    ] )
    if runningGear["features"]:
        lines.append( "Features: " + ', '.join( k + " x" + str( v ) for k, v in sorted( runningGear["features"].items() ) ) )

    lines.extend( [ "", "Couplers:" ] )
    if couplers:
        lines.extend( [
            "Coupler Face Length: " + FormatOptionalMeters( couplers["face_length_m"] ),
            "Coupler Height: " + FormatOptionalMeters( couplers["height_m"] ),
            "Centre Offset: " + FormatOptionalMeters( couplers["centre_offset_m"] ),
        ] )
    else:
        lines.append( "No COUPLER_F / COUPLER_R markers" )

    if exportWarnings:
        lines.extend( [ "", "Warnings:" ] )
        for eachWarning in exportWarnings:
            lines.append( "- " + eachWarning )

    with open( textPath, 'w', encoding='utf-8', newline='\n' ) as textFile:
        textFile.write( '\n'.join( lines ) )
        textFile.write( '\n' )

    print( "EXPORT INFO:" )
    print( "   ", jsonPath )
    print( "   ", textPath )
    for eachWarning in runningGearInfo["warnings"]:
        print( "    NOTE:", eachWarning )


#####################################
def iPrimStateAdd( iVertexState, zBias, iShader, alphaTestMode, iLightConfig, iTextures, pbrFactors = None, pbrLabel = None ):

    global ExportShape

    # see if this one's already set up
    for i in range( 0, len( ExportShape.PrimStates ) ):
        eachPrimState = ExportShape.PrimStates[i]
        if eachPrimState.iVertexState == iVertexState \
          and eachPrimState.zBias == zBias \
          and eachPrimState.iShader == iShader \
          and eachPrimState.AlphaTestMode == alphaTestMode \
          and eachPrimState.iLightConfig == iLightConfig \
          and MatchList( eachPrimState.iTextures, iTextures ) \
          and eachPrimState.PbrFactors == pbrFactors \
          and ( pbrLabel == None or eachPrimState.Label == pbrLabel ):
                return i

    # we didn't find it so add it
    i = len( ExportShape.PrimStates )
    newPrimState = PrimState()
    iHierarchy = ExportShape.VertexStates[iVertexState].iMatrix
    newPrimState.Label = ExportShape.Matrices[iHierarchy].Label
    if len( iTextures) > 0:
        texture = ExportShape.Textures[iTextures[0]]
        imagename = ExportShape.Images[texture.iImage]
        newPrimState.Label = newPrimState.Label + '_' + os.path.splitext( imagename)[0]
    if pbrLabel != None:
        newPrimState.Label = pbrLabel
    for iTexture in iTextures:
        newPrimState.iTextures.append(iTexture)
    newPrimState.zBias = zBias
    newPrimState.iVertexState = iVertexState
    newPrimState.iShader = iShader
    newPrimState.AlphaTestMode = alphaTestMode
    newPrimState.iLightConfig = iLightConfig
    newPrimState.PbrFactors = pbrFactors
    ExportShape.PrimStates.append( newPrimState )
    return i


#####################################
def iPrimitiveAppend( subObject, iPrimState ):

    i = len( subObject.Primitives )
    newPrimitive = Primitive()
    newPrimitive.iPrimState = iPrimState
    subObject.Primitives.append( newPrimitive )
    return i

#####################################
def iPrimitiveAdd( subObject, iPrimState ):

    i = len( subObject.Primitives )
    while i > 0:                                                # use the last correct entry - earlier ones could be full
        i -= 1
        primitive = subObject.Primitives[i]
        if primitive.iPrimState == iPrimState:
            return i
    #we didn't find it, so add a new one
    i = iPrimitiveAppend( subObject, iPrimState )
    return i


#####################################
class UniqueArray:

    def __init__(self, data, hash, tolerance ):
        self.data = data
        self.keys = {}
        self.hash = hash
        self.tolerance = tolerance

    def __getitem__(self, i):
        return self.data[i]

    def Match( self, v1, v2 ):
        for i in range( 0, len( v1 ) ):
            if abs( v1[i] - v2[i] ) > self.tolerance:
                return False
        return True

    def Key( self, value ):
        key = 0.0
        for v in value:
            key += v
        return round(key,self.hash)

    def IndexOf( self, value ):
        key = self.Key( value )
        index = self.keys.get(key,-1)
        while index != -1:
            storedValue = self.data[index]
            if self.Match( value, storedValue):
                return index
            key += .9  # in case of a hash collision, we advance the key this amount
            index = self.keys.get(key,-1)
        # Performance improvement, live with some duplicate values to speed up export
        global FastExport
        if FastExport:
            if len( self.keys ) > 4000:
                self.keys.clear()
        # we didn't find it so add it
        index = len( self.data )
        self.data.append( value )
        self.keys[ key ] = index
        return index

#####################################
def iVertexAdd( iPoint, iNormal, iUVs, vertexSet, color1, color2 ):

    # search index to see if a matching vertex exists
    if iPoint in vertexSet.index:
        for iVertex in vertexSet.index[iPoint]:
            vertex = vertexSet.Vertices[iVertex]
            if vertex.iPoint == iPoint and vertex.iNormal == iNormal and MatchList(vertex.iUVs,iUVs) and vertex.Color1 == color1 and vertex.Color2 == color2 :
                return iVertex

    #we didnt' find it so add a new one
    vertex = Vertex()
    vertex.iPoint = iPoint
    vertex.iNormal = iNormal
    vertex.Color1 = color1
    vertex.Color2 = color2
    for iUV in iUVs:
        vertex.iUVs.append( iUV )
    iVertex = len( vertexSet.Vertices )
    vertexSet.Vertices.append( vertex )

    #index on iPoint for speedup
    if not iPoint in vertexSet.index:
        vertexSet.index[iPoint] = []
    vertexSet.index[iPoint].append( iVertex )

    return iVertex

#####################################
def iUVPointAdd( uvPoint ):
    global UniqueUVPoints
    MSTSuvPoint =  (uvPoint[0],1-uvPoint[1])
    return UniqueUVPoints.IndexOf( MSTSuvPoint )

#####################################
def iNormalAdd( vector ):
    global UniqueNormals
    MSTSvector =  (vector[0],vector[2],vector[1] )
    return UniqueNormals.IndexOf( MSTSvector )



#####################################
# When a subObject is full, create a new empty
def SplitSubObject( subObject):
    newSubObject = SubObject( subObject.DistanceLevel )
    # DEBUG print( 'split subObject ',subObject.sequence,' into ',newSubObject.sequence )
    newSubObject.Flags = subObject.Flags
    newSubObject.Priority = subObject.Priority
    newSubObject.iHierarchy = subObject.iHierarchy
    for eachVertexSet in subObject.VertexSets:
        newVertexSet = VertexSet()
        newSubObject.VertexSets.append( newVertexSet ) #unused vertex sets are purged during write
    subObject.DistanceLevel.SubObjects.append( newSubObject )
    return newSubObject

########################################
# find the last subobject that uses the specified flags
# or return None of none found
def FindSubObject( distanceLevel, flags, priority, iHierarchy):

    # starting at the end, look for one with the needed flags
    iLast = len( distanceLevel.SubObjects ) - 1
    while iLast >= 0:
        subObject = distanceLevel.SubObjects[iLast]
        if HierarchyOptimization:
            if subObject.Flags == flags and subObject.Priority == priority and subObject.iHierarchy == iHierarchy:
                return subObject
        else:
            if subObject.Flags == flags and subObject.Priority == priority:
                return subObject
        iLast -= 1

    return None


#####################################
def ChildOf( ancestor, object ):
    if object.parent == None:
        return False
    if object.parent == ancestor:
        return True
    if ChildOf( ancestor, object.parent ):
        return True
    return False

#####################################
def ConstructMatrix( ancestor, object ):
    # construct a cumulative transfer matrix from object to ancestor
    if object == ancestor:
        return mathutils.Matrix.Translation((0,0,0))
    if object.parent == None:
        return object.matrix_local
    if object.parent == ancestor:
        return object.matrix_local
    return ConstructMatrix( ancestor, object.parent ) @ object.matrix_local


#####################################
def IsMSTSDefinedName( name ):

    # if it is one of the automatically animated, OpenRails-controlled, or
    # explicitly retained utility parts
    mstsName = MSTSName( name)
    mstsNameUpper = mstsName.upper()

    animatedParts = ('BOGIE1','BOGIE2')
    if animatedParts.count( mstsNameUpper ) > 0:
        return True

    animatedPrefixes = (
        'WHEELS',
        'WIPER',
        'DOOR_A','DOOR_B','DOOR_C','DOOR_D','DOOR_E','DOOR_F',
        'MIRROR',
        'SNAP',
        'LEFTWINDOWFRONT','RIGHTWINDOWFRONT','LEFTWINDOWREAR','RIGHTWINDOWREAR',
        'UNLOADINGPARTS',
        'ORTSBELL',
        'ORTSITEM1CONTINUOUS','ORTSITEM1TWOSTATE',
        'ORTSITEM2CONTINUOUS','ORTSITEM2TWOSTATE',
        'ORTSBRAKECYLINDER','ORTSHANDBRAKE','ORTSBRAKERIGGING'
    )
    for eachPrefix in animatedPrefixes:
        if mstsNameUpper.startswith( eachPrefix ):
            return True

    # OpenRails hard-codes support for four pantographs. Any name containing
    # PANTO and one of the supported pantograph numbers uses that trigger.
    if 'PANTO' in mstsNameUpper:
        for pantographNumber in ('1','2','3','4'):
            if pantographNumber in mstsNameUpper:
                return True

    return False


#####################################
def IsAnimated( nodeObject ):

    #it has some animation defined
    if nodeObject.animation_data != None:
        if nodeObject.animation_data.action != None:
            fcurves = GetActionFCurves( nodeObject.animation_data.action, nodeObject )
            if len(fcurves) > 0:
                return True
    return False

#####################################
def GetActionFCurves( action, nodeObject = None ):

    if action == None:
        return []

    # Blender 4.x and earlier exposed fcurves directly on Action. Blender 5.x
    # stores them in layer/strip channelbags, keyed by the object's action slot.
    fcurves = getattr( action, 'fcurves', None )
    if fcurves != None:
        return fcurves

    actionSlotHandle = None
    if nodeObject != None:
        animationData = getattr( nodeObject, 'animation_data', None )
        if animationData != None:
            actionSlot = getattr( animationData, 'action_slot', None )
            if actionSlot != None:
                actionSlotHandle = getattr( actionSlot, 'handle', None )
            if actionSlotHandle == None:
                actionSlotHandle = getattr( animationData, 'action_slot_handle', None )

    matchingFCurves = []
    for eachLayer in getattr( action, 'layers', () ):
        for eachStrip in getattr( eachLayer, 'strips', () ):
            for eachChannelbag in getattr( eachStrip, 'channelbags', () ):
                if actionSlotHandle != None:
                    channelbagSlotHandle = getattr( eachChannelbag, 'slot_handle', None )
                    channelbagSlot = getattr( eachChannelbag, 'slot', None )
                    if channelbagSlotHandle == None and channelbagSlot != None:
                        channelbagSlotHandle = getattr( channelbagSlot, 'handle', None )
                    if channelbagSlotHandle != actionSlotHandle:
                        continue

                channelbagFCurves = getattr( eachChannelbag, 'fcurves', None )
                if channelbagFCurves != None:
                    matchingFCurves.extend( channelbagFCurves )

    return matchingFCurves

#####################################
def InLodCollections( nodeObject ):

    global LodCollections
    for eachLodCollection in LodCollections:
        if nodeObject in eachLodCollection.all_objects.values():
            return True
    return False

#####################################
def IsRetained( nodeObject ):
    # return true if we should retain this level of hierarchy else collapse it down

    if InLodCollections( nodeObject ):
        return RetainNames or IsAnimated( nodeObject) or IsMSTSDefinedName( nodeObject.name )
    else:
        return False


#####################################
def MergeChildren( nodeObject, iParent ):

    for eachNode in nodeObject.children:
        if IsRetained( eachNode ):
            BuildHierarchyFrom( eachNode, iParent )
        else:
            MergeChildren( eachNode, iParent )
            hierarchyObjects[iParent].append( eachNode )

#####################################
def BuildHierarchyFrom( nodeObject, iParent ):
    global hierarchy
    global hierarchyObjects

    index = len(hierarchy)
    hierarchy.append( iParent )
    hierarchyObjects.append( [ nodeObject ] )
    MergeChildren( nodeObject, index )




#####################################
# make a blender name into a legal MSTS name
def MSTSName( name ):

    name = name.replace( '.','_')
    return name


#####################################
def CreateMSTSMatrices():
    global ExportShape
    global hierarchy
    global hierarchyObjects

    ExportShape.Matrices = []
    for i in range( 0, len( hierarchy ) ):
        thisNodeObject = hierarchyObjects[i][0]
        mstsMatrix = MSTSMatrix()
        mstsMatrix.Label = MSTSName(thisNodeObject.name)
        if hierarchy[i] != -1:
            parentNodeObject = hierarchyObjects[hierarchy[i]][0]
            blenderMatrix = ConstructMatrix( parentNodeObject, thisNodeObject )

            mstsMatrix.M11 = blenderMatrix[0][0]  # note coordinate conversion and use of new 2.62 indexing
            mstsMatrix.M13 = blenderMatrix[1][0]
            mstsMatrix.M12 = blenderMatrix[2][0]

            mstsMatrix.M31 = blenderMatrix[0][1]
            mstsMatrix.M33 = blenderMatrix[1][1]
            mstsMatrix.M32 = blenderMatrix[2][1]

            mstsMatrix.M21 = blenderMatrix[0][2]
            mstsMatrix.M23 = blenderMatrix[1][2]
            mstsMatrix.M22 = blenderMatrix[2][2]

            mstsMatrix.M41 = blenderMatrix[0][3]
            mstsMatrix.M43 = blenderMatrix[1][3]
            mstsMatrix.M42 = blenderMatrix[2][3]

        ExportShape.Matrices.append( mstsMatrix )


#####################################
# create an msts point for each vertex in the blender mesh
# return an offset into the shape's point table
def AddMeshVertexPoints( mesh, offsetMatrix ):

    iPointOffset = len( ExportShape.Points )
    for v in mesh.vertices:
        blenderPoint = offsetMatrix @ v.co
        mstspoint = (blenderPoint[0],blenderPoint[2],blenderPoint[1] )
        ExportShape.Points.append( mstspoint )

    return iPointOffset


#####################################
# update the global lowerBound and upperBound vectors
# transform its points into world coordinates via the offsetMatrix
def ExtendBoundsForMesh( mesh, offsetMatrix ):

    global UpperBound
    global LowerBound

    for eachVertex in mesh.vertices:
        v = offsetMatrix @ eachVertex.co
        if v.x > UpperBound.x:  UpperBound.x = v.x
        if v.y > UpperBound.y:  UpperBound.y = v.y
        if v.z > UpperBound.z:  UpperBound.z = v.z
        if v.x < LowerBound.x:  LowerBound.x = v.x
        if v.y < LowerBound.y:  LowerBound.y = v.y
        if v.z < LowerBound.z:  LowerBound.z = v.z



#####################################
def HasGeometry( object ):

    # make sure its not a camera, light etc that do not have geometry
    return object.type in ['MESH']  # TODO add support for 'CURVE','SURFACE','META','FONT'

#####################################
# return a per-corner smooth normal in a way that works across Blender versions
# Blender 4.1+ removed parts of the old split normal workflow; corner_normals is
# the preferred source when present, while older versions can still use triangle
# split_normals.
def GetTriangleSmoothNormal( mesh, blTriangle, triangleVertexIndex ):

    iLoop = blTriangle.loops[triangleVertexIndex]

    if hasattr(mesh, "corner_normals"):
        cornerNormal = mesh.corner_normals[iLoop]
        vector = getattr(cornerNormal, "vector", cornerNormal)
        return mathutils.Vector(vector)

    if hasattr(blTriangle, "split_normals"):
        return mathutils.Vector(blTriangle.split_normals[triangleVertexIndex])

    return mathutils.Vector(mesh.vertices[blTriangle.vertices[triangleVertexIndex]].normal)


#####################################
# adds to a sub_object in this distance_level
# iPointOffset informs the difference between the blender vertex index and the msts vertex index
# normal specifies an override to the blender supplied normal, eg Normals.Face .Out .Up .Smooth etc
# tranform the mesh points by relativeMatrix
# apply the normalOverrides
# generate triangle lists
def AddTriangleToSubObject( mesh, mstsMaterial, blTriangle , windingOrder, offsetMatrix, iPointOffset ):

    color1 = 0xFFFFFFFF   # vertex colors ( when vertex color layer not present )
    color2 = 0xFF000000

    normalOverride = mstsMaterial.normalOverride
    if normalOverride == Normals.Face:         # if we didn't specify a special normal mesh property
        if blTriangle.use_smooth:         # Per face override for smooth normals
            normalOverride = Normals.Smooth

    subObject = mstsMaterial.subObject
    vertexSet = subObject.VertexSets[mstsMaterial.iVertexState]

    iPrimitive = mstsMaterial.iPrimitive
    primitive = subObject.Primitives[iPrimitive]

    for indexList in windingOrder:
        mstsTriangle = []
        for i in indexList:
            iblVert = blTriangle.vertices[i]

            iLoop = blTriangle.loops[i]

            iUVs = []
            for eachLayer in mstsMaterial.uv_layers:
                bluv = eachLayer.data[iLoop].uv
                iUV = iUVPointAdd( bluv )
                iUVs.append(iUV)

            if normalOverride == Normals.Out:
                # use tree type tangent shading ( normals radiate out from center )
                normal = mesh.vertices[iblVert].co
                normal = offsetMatrix.to_3x3() @ normal
                normal.normalize()
            elif normalOverride == Normals.Up:
                normal = ( 0,0,1 )
            elif normalOverride == Normals.Smooth:
                # support smooth/custom normals across Blender versions
                normal = mstsMaterial.normalOverridesByVertex.get(iblVert)
                if normal == None:
                    normal = GetTriangleSmoothNormal(mesh, blTriangle, i)
                normal = offsetMatrix.to_3x3() @ normal
                normal.normalize()
            elif normalOverride == Normals.OutX:
                # radiate out from below Y axis ( ie LPSTrack100m side vegetation )
                normal = offsetMatrix.translation
                normal = Vector( (normal.x-4, 0, normal.z + 12) )
                normal.normalize()
            else:
                # flat shading uses the face normal
                normal = blTriangle.normal
                normal = offsetMatrix.to_3x3() @ normal
                normal.normalize()

            iNormal = iNormalAdd( normal )

            iPoint = iblVert + iPointOffset
            if iPoint >= len( ExportShape.Points ):
                raise Exception( 'PROGRAM ERROR:  iPoint out of range' )

            mstsTriangle.append(  iVertexAdd( iPoint, iNormal, iUVs, vertexSet, color1, color2) )

        # Console output, inform new draw call started
        if len( primitive.Triangles ) == 0:
            sequence = mstsMaterial.subObject.sequence
            if len( mstsMaterial.iTextures) > 0:
                texture = ExportShape.Textures[mstsMaterial.iTextures[0]]
                filename = ExportShape.Images[texture.iImage]
            else:
                filename = ''
            # DEBUG print( "                           SubObject ",sequence," Draw ", filename, " ", mstsMaterial.blMaterial.msts.Transparency, " ",mstsMaterial.blMaterial.msts.Lighting, " MipBias=",mstsMaterial.blMaterial.msts.MipMapLODBias )
            print( "                              Draw ", filename, " ", mstsMaterial.blMaterial.msts.Transparency, " ",mstsMaterial.blMaterial.msts.Lighting, " MipBias=",mstsMaterial.blMaterial.msts.MipMapLODBias )

        primitive.Triangles.append( mstsTriangle )
        # add a face normal ( used by MSTS for culling purposes )
        normal =  offsetMatrix.to_3x3() @ blTriangle.normal
        normal.normalize()
        primitive.iNormals.append( iNormalAdd( normal ) )


# build one for each material in the mesh
class MSTSMaterialDetail:

    def __init__(self ):

        self.flags = '00000400 -1 -1 000001d2 000001c4'
        self.priority = 0
        self.uv_layers = []
        self.normalOverride = Normals.Face
        self.normalOverridesByVertex = {}
        self.subObject = None
        self.iTextures = []
        self.uvops = []
        self.zBias = 0.0
        self.vertexFlags = 0
        self.vertexLight = LightingOptions[ 'NORMAL' ]
        self.alphaTestMode = 0
        self.iShader = 0
        self.iLightConfig = 0
        self.iVertexState = 0
        self.iHierarchy = 0
        self.iPrimState = 0
        self.subObject = None
        self.iPrimitive = 0
        self.blMaterial = None   # corresponding Blender material


def GetMSTSMaterialDetails( distanceLevel, mesh, blMaterial, normalOverride, normalOverridesByVertex, iHierarchy, objectName):

    # the evaluated mesh holds depsgraph copies of its materials; their MSTS settings can be stale
    # until the material is tagged for update ( eg settings changed from a script ), so read the original
    blMaterial = getattr( blMaterial, 'original', blMaterial )

    mstsMaterial = MSTSMaterialDetail()

    mstsMaterial.blMaterial = blMaterial

    mstsMaterial.iHierarchy = iHierarchy

    mstsMaterial.normalOverride = normalOverride
    mstsMaterial.normalOverridesByVertex = normalOverridesByVertex

    if blMaterial.msts.Transparency == 'ALPHA':
        mstsMaterial.flags = '00000400 -1 -1 000001d2 000001c4'
        mstsMaterial.priority = 1
    elif blMaterial.msts.Transparency == 'ALPHA_SORT':
        mstsMaterial.flags = '00000500 0 0 000001d2 000001c4'
        mstsMaterial.priority = 2
    if blMaterial.msts.Lighting.startswith( 'SPECULAR'):
        # clear bit 10
        # eg  00000500 become 00000100 and 0000400 becomes  00000000
        d5 = int(mstsMaterial.flags[5],16)
        d5 &= 0b1011
        mstsMaterial.flags = mstsMaterial.flags[0:5]+hex(d5)[2]+mstsMaterial.flags[6:]

    subObject = FindSubObject( distanceLevel, mstsMaterial.flags, mstsMaterial.priority, iHierarchy)

    if subObject == None:
        # create the required subobject
        subObject = SubObject(distanceLevel)
        # DEBUG print( "new subobject ", subObject.sequence )
        subObject.Flags = mstsMaterial.flags
        subObject.Priority = mstsMaterial.priority
        subObject.iHierarchy = mstsMaterial.iHierarchy
        # every vertex_state needs a matching vertex_set
        for eachVertexState in ExportShape.VertexStates:    # note, unused vertexsets are purged at during write
            subObject.VertexSets.append( VertexSet() )
        distanceLevel.SubObjects.append( subObject )

    mstsMaterial.subObject = subObject

    #  one uv set for every texture in the prim state ( Classic and PBR base/ORM/normal share it )
    #  'UVMap' when present, else the render UV map ( eg FBX/glTF imports name it differently )
    activeRenderName = None
    for eachLayer in mesh.uv_layers:
        if eachLayer.active_render:
            activeRenderName = eachLayer.name
    uvLayerName = ChooseUVLayerName( [ eachLayer.name for eachLayer in mesh.uv_layers ], activeRenderName )
    if uvLayerName == None:
        raise MyException( "Missing UVMap in: " + objectName)
    if uvLayerName != 'UVMap' and objectName not in ExportUVLayerNotes:
        ExportUVLayerNotes.add( objectName )
        print( "    NOTE: " + objectName + " has no 'UVMap', using UV map '" + uvLayerName + "'" )
    mstsMaterial.uv_layers = [ mesh.uv_layers[uvLayerName] ]


    # find image used by material
    imageName, imageSourcePath = BaseColorImageDetailsFrom( blMaterial ) # imageName may return None
    RegisterTextureCopyCandidate( imageName, imageSourcePath )
    mipMapLODBias = blMaterial.msts.MipMapLODBias
    mstsMaterial.iTextures.append( iTextureAdd( imageName, mipMapLODBias ) )
    textureAddressMode = 1 # repeat
    # textureAddressMode = 3   # extend edges
    # textureAddressMode = 4   # clamp with border
    # textureAddressMode = 2   # mirror
    mstsMaterial.uvops.append( ( UVOpCopy, textureAddressMode ) )

    # now configure options based on the material settings
    mstsMaterial.zBias = 0.0

    # Set Up Vertex Lighting
    mstsMaterial.vertexFlags = 0
    mstsMaterial.vertexLight = LightingOptions[ blMaterial.msts.Lighting ]

    if blMaterial.msts.Transparency == 'CLIP':
        mstsMaterial.alphaTestMode = 1
    else:
        mstsMaterial.alphaTestMode = 0

    # PBR ( Open Rails only ): base color, ORM and normal textures, factors go to the sidecar
    pbrFactors = None
    pbrLabel = None
    if getattr( blMaterial.msts, 'Shading', 'CLASSIC' ) == 'PBR':
        pbrLabel = PbrPrimStateLabel( blMaterial.name )
        mstsMaterial.iShader = iShaderAdd( PbrShaderName( blMaterial.msts.Transparency ) )
        ormName, ormSourcePath = OrmImageDetailsFrom( blMaterial )
        normalName, normalSourcePath = NormalImageDetailsFrom( blMaterial )
        iOrm = None
        iNormal = None
        if ormName != None:
            RegisterTextureCopyCandidate( ormName, ormSourcePath )
            iOrm = iTextureAdd( ormName, mipMapLODBias )
        if normalName != None:
            RegisterTextureCopyCandidate( normalName, normalSourcePath )
            iNormal = iTextureAdd( normalName, mipMapLODBias )
        mstsMaterial.iTextures = PbrTexIdxs( mstsMaterial.iTextures[0], iOrm, iNormal )
        pbrFactors = PbrFactorsFrom( blMaterial, iOrm != None )
        ExportPbrMaterials[blMaterial.name] = ( ormName != None, normalName != None )
    elif blMaterial.msts.Lighting == "EMISSIVE":
        if blMaterial.msts.Transparency == 'OPAQUE':
            mstsMaterial.iShader = iShaderAdd( 'Tex' )
        else:
            mstsMaterial.iShader = iShaderAdd( 'BlendATex' )
    else:
        if blMaterial.msts.Transparency == 'OPAQUE':
            mstsMaterial.iShader = iShaderAdd( 'TexDiff' )
        else:
            mstsMaterial.iShader = iShaderAdd( 'BlendATexDiff' )


    mstsMaterial.iLightConfig = iLightConfigAdd( mstsMaterial.uvops )
    mstsMaterial.iVertexState = iVertexStateAdd( mstsMaterial.vertexFlags, iHierarchy, mstsMaterial.vertexLight, mstsMaterial.iLightConfig )

    mstsMaterial.iPrimState = iPrimStateAdd( mstsMaterial.iVertexState, mstsMaterial.zBias, mstsMaterial.iShader, mstsMaterial.alphaTestMode, mstsMaterial.iLightConfig, mstsMaterial.iTextures, pbrFactors, pbrLabel )
    mstsMaterial.iPrimitive = iPrimitiveAdd( subObject, mstsMaterial.iPrimState )


    return mstsMaterial



#####################################
# add this mesh,
# create any needed subObjects
# create a prim_state referencing iHierarchy
# translate the mesh points by relativeMatrix
# apply the normalOverrides
# transfer all vertex points to msts points
# generate triangle lists
def AddMesh( distanceLevel, mesh, iHierarchy, offsetMatrix, normalsProperty, objectName ):

    print( '              triangles = ', len( mesh.loop_triangles ) )

    # determine normal override from the object Properties
    normalOverride = Normals.Face
    if normalsProperty == 'UP':
        normalOverride = Normals.Up
    elif normalsProperty == 'OUT':
        normalOverride = Normals.Out
    elif normalsProperty == 'FILLET':
        normalOverride = Normals.Fillet
    elif normalsProperty == "OUTX":
        normalOverride = Normals.OutX
    # evaluate any special handling for normals
    #   Note: these may be overriden 'per face' in AddFaceToSubObject
    normalOverridesByVertex = {}

    if normalOverride == Normals.Fillet:
        # preprocess normals for filleted appearance
        # verts in a flat face will use the face normal
        # verts in a smoothed face use the normal of the adjacent flat face
        # Do not assign to mesh.vertices[i].normal: computed mesh normals are not
        # writable/reliable across newer Blender versions. Keep exporter-only
        # overrides instead.
        for tri in mesh.loop_triangles:
            if not tri.use_smooth:
                for iVert in tri.vertices:
                    normalOverridesByVertex[iVert] = mathutils.Vector(tri.normal)
        # now handle them like standard smoothed normals
        normalOverride = Normals.Face

    # for every vertex in the blender mesh, add a corresponding msts point
    iPointOffset = AddMeshVertexPoints( mesh, offsetMatrix )

    ExtendBoundsForMesh( mesh, offsetMatrix @ hierarchyObjects[iHierarchy][0].matrix_world )

    # create msts materials for each mesh material
    mstsMaterials = []
    for blMaterial in mesh.materials:
        if blMaterial != None:
            mstsMaterials.append( GetMSTSMaterialDetails( distanceLevel, mesh, blMaterial, normalOverride, normalOverridesByVertex, iHierarchy, objectName ) )
        else:
            raise MyException( "Empty Material on object: " + objectName )

    #if scale is negative, invert winding order of triangles
    scale = offsetMatrix.to_scale()
    sign = scale.x * scale.y * scale.z
    if sign < 0:
       windingOrder = ( (0,1,2),  ) #inverted
    else:
       windingOrder = ( (0,2,1),  ) #forward


    # for speedup, resolve unique points only per mesh
    global UniqueUVPoints
    global UniqueNormals
    UniqueUVPoints.keys.clear()
    UniqueNormals.keys.clear()

    for iTriangle in range( 0, len( mesh.loop_triangles ) ):

        if iTriangle % 10 == 0:   # reduce the update rate
            UpdateProgress()

        blTriangle = mesh.loop_triangles[iTriangle]

        if blTriangle.material_index < len( mstsMaterials ):
            mstsMaterial = mstsMaterials[ blTriangle.material_index ]
        else:
            raise MyException( "Missing Materials on object: " + objectName )

        # check if the subobject is full
        subObject = mstsMaterial.subObject
        vertexCount = 0
        for eachVertexSet in subObject.VertexSets:
            vertexCount += len( eachVertexSet.Vertices )

        if vertexCount + 3 > MaxVerticesPerSubObject:
            # subObject is full so start a new one
            subObject = SplitSubObject( subObject)
            mstsMaterial.iPrimitive = iPrimitiveAdd( subObject, mstsMaterial.iPrimState )
            mstsMaterial.subObject = subObject

        # check if the primitive is full
        iPrimitive = mstsMaterial.iPrimitive
        primitive = subObject.Primitives[iPrimitive]

        if len(primitive.Triangles) * 3 + 3 > MaxVerticesPerPrimitive:
            # primitive is full so start a new one
            iPrimitive = iPrimitiveAppend( subObject, mstsMaterial.iPrimState )
            primitive = subObject.Primitives[iPrimitive]
            mstsMaterial.iPrimitive = iPrimitive


        AddTriangleToSubObject( mesh, mstsMaterial, blTriangle, windingOrder, offsetMatrix, iPointOffset )


#####################################
# add this collection and any child collections
def AddCollections( distanceLevel, collection, iHierarchy, relativeMatrix ):

    for eachObject in collection.objects:
        AddObject( distanceLevel, eachObject, iHierarchy, relativeMatrix @ eachObject.matrix_world )

    for eachChild in collection.children:
        AddCollections( distanceLevel, eachChild, iHierarchy, relativeMatrix )


#####################################
# add this object,
# transform its vertices by relativeMatrix
# link it to iHierarchy
def AddObject( distanceLevel, object, iHierarchy, relativeMatrix ):

        print( '    ',object.name )


        if object.is_instancer and object.instance_collection != None:

            # its a group instance, process each of its subobjects
            collection = object.instance_collection
            AddCollections( distanceLevel, collection, iHierarchy, relativeMatrix )

        # make sure its not a camera, light etc that do not have geometry
        elif HasGeometry( object ):

            # TODO handle particles
            # TODO handle dupliverts

            # determine normal override from the object Properties
            normalsProperty = object.data.get( 'NORMALS', '' )

            # Apply Modifiers as PREVIEW
            #depsgraph = bpy.context.evaluated_depsgraph_get()
            #ob_to_convert = object.evaluated_get(depsgraph)
            #Update here for Blender 4.1
            #mesh = ob_to_convert.to_mesh()
            
            evaluated_obj, mesh = get_evaluated_mesh(object)
            try:
                if hasattr(mesh, "calc_normals_split"):
                    mesh.calc_normals_split()
                
                mesh.calc_loop_triangles()

                AddMesh( distanceLevel, mesh, iHierarchy, relativeMatrix, normalsProperty, object.name )
            finally:
                release_evaluated_mesh(evaluated_obj)




#####################################
# eg MAIN_1000
# return ( 'MAIN',1000 )
def LodDistanceFromName( collectionName ):

    split = collectionName.rsplit( '_',1 )
    if len( split ) == 2:
        if split[0] != '':
            suffix = split[1]
            if suffix.isnumeric( ):
                distance = int( suffix )
                return distance

    return None



#####################################
# Add the specified   distanceLevel to the first LodControl
# Scan the hierarchy for objects that are in this collection and add them
# if it turns out to be empty, trim it out
def AppendDistanceLevel( lodCollection ):

    global ExportShape
    global hierarchy
    global hierarchyObjects

    distanceLimit = LodDistanceFromName( lodCollection.name )

    print( "DLEVEL "+str(distanceLimit) )
    # add the distance level
    lodControl = ExportShape.LodControls[0]
    distanceLevel = DistanceLevel( lodControl )
    distanceLevel.Selection = distanceLimit
    distanceLevel.Hierarchy = hierarchy
    lodControl.DistanceLevels.append( distanceLevel )

    for iHierarchy in range( 0, len( hierarchy ) ):
        for object in hierarchyObjects[iHierarchy]:
            if object in lodCollection.all_objects.values():
                nodeObject = hierarchyObjects[iHierarchy][0]
                relativeMatrix =  ConstructMatrix( nodeObject, object )
                AddObject( distanceLevel, object, iHierarchy, relativeMatrix )


    distanceLevel.SubObjects.sort( key=lambda subObject: subObject.Priority )

    if len( distanceLevel.SubObjects) == 0 or len( distanceLevel.SubObjects[0].Primitives ) == 0:
        print( 'WARNING - empty distance level ',distanceLevel.Selection )
        del lodControl.DistanceLevels[ len( lodControl.DistanceLevels )-1 ]



#####################################
# return a vector representing the geometric center of all the geometry
def FindCenter(  ):
    center = ( UpperBound + LowerBound ) / 2.0
    return center


#####################################
# from the bounds about the specified center
def FindBoundingRadius( center ):

    v = UpperBound - center
    BoundingRadiusSquared = v.x*v.x+v.y*v.y+v.z*v.z
    v = LowerBound - center
    dSquared = v.x*v.x+v.y*v.y+v.z*v.z
    if dSquared>BoundingRadiusSquared:
        BoundingRadiusSquared = dSquared
    return sqrt( BoundingRadiusSquared )

#####################################
def CompactPoints():
    global ExportShape

    oldPoints = ExportShape.Points
    ExportShape.Points = []
    uniquePoints = UniqueArray( ExportShape.Points,3,0.0001 )
    conversion = []

    for eachPoint in oldPoints:
       conversion.append( uniquePoints.IndexOf( eachPoint ) )

    for eachLODControl in ExportShape.LodControls:
        for eachDistanceLevel in eachLODControl.DistanceLevels:
            for eachSubObject in eachDistanceLevel.SubObjects:
                for eachVertexSet in eachSubObject.VertexSets:
                    for eachVertex in eachVertexSet.Vertices:
                        eachVertex.iPoint = conversion[eachVertex.iPoint]

#####################################
# remove empty primitives
def CompactPrimitives( ):

    emptyCount = 0
    for eachLODControl in ExportShape.LodControls:
        for eachDistanceLevel in eachLODControl.DistanceLevels:
            for eachSubObject in eachDistanceLevel.SubObjects:
                OKPrimitives = []
                for eachPrimitive in eachSubObject.Primitives:
                    if len( eachPrimitive.Triangles ) > 0:
                        OKPrimitives.append( eachPrimitive )
                    else:
                        emptyCount += 1
                eachSubObject.Primitives = OKPrimitives

    # DEBUG print ( "Compacting ",emptyCount," Empty Primitives" )

#####################################
# remove empty subobjects
def CompactSubObjects( ):

    emptyCount = 0
    for eachLODControl in ExportShape.LodControls:
        for eachDistanceLevel in eachLODControl.DistanceLevels:
                OKSubObjects = []
                for eachSubObject in eachDistanceLevel.SubObjects:
                    if len( eachSubObject.Primitives ) > 0:
                        OKSubObjects.append( eachSubObject )
                    else:
                        emptyCount += 1
                eachDistanceLevel.SubObjects = OKSubObjects

    # DEBUG print ( "Compacting ",emptyCount," Empty SubObjects" )


#####################################
def GetFcurvesByArrayIndex( fcurves, dataPath ):

    indexedFCurves = {}
    for eachFCurve in fcurves:
        if eachFCurve.data_path == dataPath:
            indexedFCurves[eachFCurve.array_index] = eachFCurve
    return indexedFCurves

#####################################
def GetFcurveFrames( indexedFCurves ):

    frames = set()
    for eachFCurve in indexedFCurves.values():
        for eachKey in eachFCurve.keyframe_points:
            frames.add( eachKey.co[0] )
    return sorted( frames )

#####################################
def EvaluateFcurve( indexedFCurves, arrayIndex, frame, defaultValue ):

    fcurve = indexedFCurves.get( arrayIndex )
    if fcurve == None:
        return defaultValue
    return fcurve.evaluate( frame )

#####################################
def CreateEulerRotationController( fcurves, defaultRotation ):

    rotationController = RotationController()
    indexedFCurves = GetFcurvesByArrayIndex( fcurves, 'rotation_euler' )

    for frame in GetFcurveFrames( indexedFCurves ):
        key = RotationKey()
        key.Frame = frame
        x = EvaluateFcurve( indexedFCurves, 0, frame, defaultRotation[0] )
        y = EvaluateFcurve( indexedFCurves, 1, frame, defaultRotation[1] )  #Note coordinate conversion
        z = EvaluateFcurve( indexedFCurves, 2, frame, defaultRotation[2] )

        euler = mathutils.Euler( ( x,y,z ), 'XYZ' )
        quat = euler.to_quaternion()

        key.W = quat.w
        key.X = quat.x
        key.Y = quat.z
        key.Z = quat.y
        rotationController.Keys.append( key )

    return rotationController


#####################################
def CreateRotationController( fcurves, defaultRotation ):

    rotationController = RotationController()
    indexedFCurves = GetFcurvesByArrayIndex( fcurves, 'rotation_quaternion' )

    for frame in GetFcurveFrames( indexedFCurves ):
        key = RotationKey()
        key.Frame = frame
        key.W = EvaluateFcurve( indexedFCurves, 0, frame, defaultRotation[0] )
        key.X = EvaluateFcurve( indexedFCurves, 1, frame, defaultRotation[1] )
        key.Y = EvaluateFcurve( indexedFCurves, 3, frame, defaultRotation[3] )  #Note coordinate conversion
        key.Z = EvaluateFcurve( indexedFCurves, 2, frame, defaultRotation[2] )
        rotationController.Keys.append( key )

    return rotationController

#####################################
def CreateLinearController( fcurves, defaultLocation ):

    linearController = PositionController()
    indexedFCurves = GetFcurvesByArrayIndex( fcurves, 'location' )

    for frame in GetFcurveFrames( indexedFCurves ):
        key = LinearKey()
        key.Frame = frame
        key.X = EvaluateFcurve( indexedFCurves, 0, frame, defaultLocation[0] )
        key.Y = EvaluateFcurve( indexedFCurves, 2, frame, defaultLocation[2] )  #Note coordinate conversion
        key.Z = EvaluateFcurve( indexedFCurves, 1, frame, defaultLocation[1] )
        linearController.Keys.append( key )

    return linearController

#####################################
def CreateAnimationNode( nodeObject ):

    animationNode = AnimationNode()
    animationNode.Label = nodeObject.name
    if nodeObject.animation_data != None:
        if nodeObject.animation_data.action != None:
            fcurves = GetActionFCurves( nodeObject.animation_data.action, nodeObject )
            processedDataPaths = set()
            iFC = 0
            while iFC < len( fcurves ):
                dataPath = fcurves[iFC].data_path
                if dataPath in processedDataPaths:
                    iFC += 1
                elif dataPath == 'rotation_quaternion':
                    animationNode.Controllers.append( CreateRotationController( fcurves, nodeObject.rotation_quaternion ) )
                    processedDataPaths.add( dataPath )
                    iFC += 1
                elif dataPath == 'rotation_euler':
                    animationNode.Controllers.append( CreateEulerRotationController( fcurves, nodeObject.rotation_euler ) )
                    processedDataPaths.add( dataPath )
                    iFC += 1
                elif dataPath == 'location':
                    animationNode.Controllers.append( CreateLinearController( fcurves, nodeObject.location ) )
                    processedDataPaths.add( dataPath )
                    iFC += 1
                else:
                    print( 'Unknown controller type ',dataPath,' in ',nodeObject.name )
                    iFC += 1


    return animationNode

#####################################

class SceneCenterObject:    # a proxy to represent a node object at the center of the scene

    is_instancer = False
    type = 'PROXY'  # made up for this application, not one of Blender's recognized types
    animation_data = None
    matrix_world = Matrix()

    def __init__(self  ):
        self.children = []
        self.name = "MAIN"

    def get( self, parameter, default):
        return default

#####################################
def ExportShapeFile( collectionName, MSTSFilePath ):

    global ExportShape
    ExportShape = Shape()

    global UniqueUVPoints
    global UniqueNormals
    global UniqueColors
    global UniqueLightMaterials
    UniqueUVPoints = UniqueArray( ExportShape.UVPoints, 3, 0.0001 )
    UniqueNormals = UniqueArray( ExportShape.Normals, 2, 0.001 )
    UniqueColors = UniqueArray( ExportShape.Colors, 3, 0.0001 )
    UniqueLightMaterials = UniqueArray( ExportShape.LightMaterials, 1,1 )

    global UpperBound
    global LowerBound
    UpperBound = mathutils.Vector( ( -100000,-100000,-100000 ))
    LowerBound = mathutils.Vector( ( 100000, 100000, 100000 ) )

    global hierarchy        # linked list ie [-1,    0,1,1,0 ]
    global hierarchyObjects  # a list of objects for each level of the hierarchy, first element in list is the retained node [ MAIN, BOGIE1, WHEELS11, WHEELS12 .. ]
    hierarchy = []
    hierarchyObjects = []

    global LastSubObject
    global LastMaterial
    global LastiMatrix
    global LastiPrimState
    LastSubObject = None
    LastMaterial = None
    LastiMatrix = -1
    LastiPrimState = 0

    global ExportTextureSources
    ExportTextureSources = {}

    global ExportPbrMaterials
    ExportPbrMaterials = {}
    global ExportSdWarnings
    ExportSdWarnings = []
    global ExportUVLayerNotes
    ExportUVLayerNotes = set()

    # For now, support a single LOD control
    lodControl = LodControl( ExportShape )
    ExportShape.LodControls.append( lodControl )

    mainCollection = bpy.context.scene.collection.children[collectionName]

    # get a sorted list of valid LOD Collections in MAIN
    lodNames = []
    for eachChild in mainCollection.children:
        childName = eachChild.name
        if childName.startswith( 'MAIN_' ):
            if LodDistanceFromName( childName ) != None:
                lodNames.append( childName )
    
    # the natsort lambda splits the input string "s" into groups of non-digits and digits using a regex
    # and enables sorting the "lodNames" list correctly even without leading zeros in the lod distance.
    # it is equivalent to using "lodNames.sort(key=int)" for groups of digits in a string and lodNames.sort()
    # for the remaining non-numerical characters. but all of it happens in a single call to ".sort()".
    # it is case-insensitive for the remaining non-numerical characters due to the ".tolower()" call.
    #
    # examples:
    # ['MAIN_1200', 'MAIN_400', 'MAIN_150'] would be sorted into ['MAIN_150', 'MAIN_400', 'MAIN_1200']
    # ['MAIN_1200', 'MAIN_0400', 'MAIN_0150'] would be sorted into ['MAIN_0150', 'MAIN_0400', 'MAIN_1200']
    # ['main_1200', 'MAIN_0400randomstuff', 'mAiN_150'] would be sorted into ['mAiN_150', 'MAIN_0400randomstuff', 'main_1200']
    natsort = lambda s: [int(t) if t.isdigit() else t.lower() for t in re.split(r'(\d+)', s)]
    lodNames.sort(key=natsort)

    global LodCollections
    LodCollections = []
    for eachName in lodNames:
        LodCollections.append( mainCollection.children[eachName] )

    if len( LodCollections ) == 0:
        raise MyException( "No LOD collections in MAIN, eg MAIN_2000" )


    # add root objects to scene center
    rootObject = SceneCenterObject( )  # make everything relative to the scene center
    for eachObject in bpy.context.scene.objects:
        if eachObject.parent == None:
            rootObject.children.append( eachObject)

    BuildHierarchyFrom( rootObject, -1 )  # create global hierarchy array

    CreateMSTSMatrices( )

    # create a distance level for each one specified in MAIN
    for eachLodCollection in LodCollections:
        AppendDistanceLevel( eachLodCollection )

    # export animations
    if len( bpy.data.actions ) > 0:
        animation = Animation()
        ExportShape.Animations.append(animation)
        animation.FrameCount = bpy.context.scene.frame_end
        animation.FrameRate = 30
        for eachNode in hierarchyObjects:
            animation.AnimationNodes.append( CreateAnimationNode( eachNode[0] ) )

    # set up the volume sphere
    volumeSphere = VolumeSphere()
    # center = FindCenter( rootObject )  OR doesn't display properly with a computed center,
    center = rootObject.matrix_world.translation
    radius = FindBoundingRadius( center )
    MSTSvector = MSTSVectorFromBlender( center )
    volumeSphere.Vector = MSTSvector
    volumeSphere.Radius = radius * 1.1  # add some safety margin
    ExportShape.Volumes.append( volumeSphere )

    print()
    print ( "Compacting ",len( ExportShape.Points )," Points ", end='' )
    CompactPoints()
    print ( " To ",len( ExportShape.Points ) )
    CompactPrimitives()
    CompactSubObjects()
    OrderPbrShaders()

    ExportShape.Write( MSTSFilePath )
    CopyReferencedTextures( MSTSFilePath )
    WritePbrSidecar( MSTSFilePath )
    WriteExportInfoFiles( MSTSFilePath, volumeSphere )

    # Reporting
    print ( )
    for lodControl in ExportShape.LodControls:
        for distanceLevel in lodControl.DistanceLevels:
            triangleCount = 0
            primitiveCount = 0
            for eachSubObject in distanceLevel.SubObjects:
                for primitive in eachSubObject.Primitives:
                    if len( primitive.Triangles ) > 0:
                        primitiveCount += 1
                        triangleCount += len(primitive.Triangles)
            print ( "LOD: ",distanceLevel.Selection )
            print ( "     Triangles  = ", triangleCount )
            print ( "     Draw Calls = ", primitiveCount )
    print ( "IMAGES:" )
    for eachImage in ExportShape.Images:
        print( "   ",eachImage )
    print()
    return


'''  LIBRARY FUNCTIONS
All code below uses the MSTS coordinate system.

Structure matches the MSTS .s file with the following
top level name substitutions:

VolumeSphere
Matrix
VertexState
Texture
PrimState
Vertex
Primitive
VertexSet
SubObject
DistanceLevel
LodControl
RotationKey
TCBRotationKey
LinearKey
PositionController
RotationController
AnimationNode
Animation

This structure matches the MSTS .s file with the following exceptions

Add vertices to vertex_sets, not subobject.vertices as in MSTS.
It not needed to populate the sub_object_header data.

    Both of the above are generated from the underlying data on write.

'''

import codecs
import io
import bpy

import math
from math import *



####################################
class STFWriter:
####################################
#
# Writes an MSTS structured unicode text file
#


        def __init__( self, filename, compress = False ):
                self.filename = filename
                self.compress = compress
                if compress:
                        self.f = io.StringIO( newline = '' )    # compressed on Close
                else:
                        self.f = codecs.open(filename, 'w', encoding='utf-16')

        def WriteLine( self, string ):
                self.f.write( string )
                self.f.write( '\r\n' )

        def Write( self, string ):
                self.f.write( string )

        def Close(self ):
                if not self.compress:
                        self.f.close()
                        return
                text = self.f.getvalue()
                self.f.close()
                payload, data = CompressShapeText( text )
                with open( self.filename, 'wb' ) as outFile:
                        outFile.write( data )
                # read back the file as written and check it decodes to the same shape
                with open( self.filename, 'rb' ) as inFile:
                        written = inFile.read()
                CheckCompressedShape( written, payload )
                print( "Compressed S file ( binary, SIMISA@F ):", len( text ) * 2, "bytes of text written as", len( written ), "bytes" )


#####################################
# Compressed S file ( Compress S File option ). The exported text is converted to MSTS binary
# tokens ( JINX0s1b ) and written as a zlib compressed SIMISA@F file, the form of the original
# MSTS shapes and of FFEDIT compress / ORZIP binary. ShapeViewer, Shape File Manager and ORZIP
# expect this form; compressed *text* ( UTF-16 SIMISA@F ) loads in Open Rails but not in them.
# The conversion uses an unmodified copy of ORZIP in orzip_vendor/ ( see VENDORED.md ), loaded
# only when the option is used. The .sd file is never compressed ( Open Rails STFReader cannot read it ).
OrzipVendorVersion = '1.2.0'

def LoadOrzip():
        # returns ( orzip, orzip_defs ) from orzip_vendor/; orzip imports orzip_defs and
        # orzip_grammar by plain module name, so all three are imported from that folder
        import importlib
        import sys
        vendorDir = os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), 'orzip_vendor' )
        names = ( 'orzip_defs', 'orzip_grammar', 'orzip' )
        sys.path.insert( 0, vendorDir )
        try:
                modules = [ importlib.import_module( name ) for name in names ]
        except ImportError as error:
                raise MyException( "Compress S File: cannot load the ORZIP files in " + vendorDir + ": " + str( error ) )
        finally:
                sys.path.remove( vendorDir )
        for module in modules:
                moduleDir = os.path.dirname( os.path.abspath( getattr( module, '__file__', '' ) or '' ) )
                if os.path.normcase( moduleDir ) != os.path.normcase( vendorDir ):
                        raise MyException( "Compress S File: another '" + module.__name__ + "' module is loaded in Blender ( " + str( getattr( module, '__file__', None ) ) + " )" )
        return modules[2], modules[0]

def CompressShapeText( text ):
        # returns ( binary payload, compressed file bytes )
        orzip, orzipDefs = LoadOrzip()
        try:
                payload = orzip.text_to_payload( text, orzipDefs )
                return payload, orzip.compress_container( payload )
        except orzip.ORZIPError as error:
                raise MyException( "Compress S File: cannot convert the shape to binary: " + str( error ) )

def CheckCompressedShape( data, payload ):
        # the file must hold exactly the payload, and the payload must decode to text that
        # encodes back to the same bytes ( ORZIP roundtrip check )
        orzip, orzipDefs = LoadOrzip()
        try:
                written = orzip.extract_binary_payload( data, strict_trailing = True )
                same = written == payload and orzip.text_to_payload( orzip.payload_to_text( written, orzipDefs ), orzipDefs ) == payload
        except orzip.ORZIPError as error:
                raise MyException( "Compressed S file check failed: " + str( error ) )
        if not same:
                raise MyException( "Compressed S file check failed: the written file does not decode to the exported shape" )




########################################
class VolumeSphere:

        def __init__( self ):
            self.Vector = ( 0.0,0.0,0.0 )
            self.Radius = 100.0

        def Write( self, stf ):
            stf.WriteLine( '        vol_sphere (' )
            stf.WriteLine( '            vector ( {0} {1} {2} ) {3}'.format( self.Vector[0],self.Vector[1],self.Vector[2],self.Radius))
            stf.WriteLine( '        )' )



########################################
class MSTSMatrix:

        def __init__( self ):
            self.Label = 'MAIN'
            self.M11 = 1.0
            self.M12 = 0.0
            self.M13 = 0.0
            self.M21 = 0.0
            self.M22 = 1.0
            self.M23 = 0.0
            self.M31 = 0.0
            self.M32 = 0.0
            self.M33 = 1.0
            self.M41 = 0.0
            self.M42 = 0.0
            self.M43 = 0.0


        def Write( self, stf ):
            stf.WriteLine( '        matrix {0} ( {1} {2} {3} {4} {5} {6} {7} {8} {9} {10} {11} {12} )'.format( self.Label,self.M11,self.M12,self.M13,self.M21,self.M22,self.M23,self.M31,self.M32,self.M33,self.M41,self.M42,self.M43 ))


########################################
class VertexState:

    def __init__( self ):
        self.Flags = 0
        self.iMatrix = 0
        self.iLightMaterial = -5
        self.iLightConfig = 0

    def Write( self, stf ):
        stf.WriteLine( '        vtx_state ( {0:08X} {1} {2} {3} 00000002 )'.format( self.Flags, self.iMatrix, self.iLightMaterial, self.iLightConfig ))



########################################
class Texture:

    def __init__(self):
        self.iImage = 0
        self.iFilter = 0
        self.MipMapLODBias = 0 # often -3 in MSTS


    def Write( self, stf ):
        stf.WriteLine( '        texture ( {0} {1} {2} ff000000 )'.format( self.iImage,self.iFilter,self.MipMapLODBias))

########################################
class UVOpCopy:   # uv_op_copy

    def __init__( self ):
        self.TextureAddressMode = 0     #TexAddrMode
        self.SourceUVIndex = 0          #SrcUVIdx

    def Write( self, stf ):
        stf.WriteLine( '                uv_op_copy ( {0} {1} )'\
                .format( self.TextureAddressMode, self.SourceUVIndex ) )

########################################
class UVOpReflectMapFull:   #uv_op_reflectmap        ==> :uint,TexAddrMode .

    def __init__( self ):
        self.TextureAddressMode = 0     #TexAddrMode

    def Write( self, stf ):
        stf.WriteLine( '                uv_op_reflectmapfull ( {0} )'\
                .format( self.TextureAddressMode ) )

########################################
class LightConfig:       #light_model_cfg         ==> :dword,flags :uv_ops .

    def __init__( self ):
        self.UVOps = []

    def Write( self, stf ):
        stf.WriteLine( '		light_model_cfg ( 00000000' )
        count = len( self.UVOps )
        stf.WriteLine( '			uv_ops ( {0}'.format( count ) )
        for i in range( 0, count ):
            self.UVOps[i].Write( stf )
        stf.WriteLine( '			)' )
        stf.WriteLine( '		)' )


########################################
class PrimState:

                    # eg        prim_state (    00000000 0
                    #                                        tex_idxs ( 1 0 ) 0 0 0 0 1
                    #                                   )

    def __init__( self ):
        self.Label = ''
        self.iShader = 0
        self.iTextures = []
        self.ZBias = 0.0
        self.iVertexState = 0
        self.AlphaTestMode = 1
        self.iLightConfig = 0
        self.ZBufMode = 1
        self.PbrFactors = None    # PBR ( Open Rails only ) factors for the .s.tsre.json sidecar; None = classic


    def Write( self,stf ):
        stf.WriteLine( '        prim_state {0} ( 00000000 {1}'.format( self.Label,self.iShader) )
        stf.Write( '            tex_idxs ( {0}'.format(len(self.iTextures)) )
        for eachiTexture in self.iTextures:
            stf.Write( ' {0}'.format( eachiTexture ) )
        zBias = self.ZBias
        if self.PbrFactors != None:
            zBias = '{0:g}'.format( self.ZBias )   # PBR prim states follow the TSRE excerpt: 0, not 0.0
        stf.WriteLine(' ) {0} {1} {2} {3} {4}'.format( zBias,self.iVertexState, self.AlphaTestMode, self.iLightConfig, self.ZBufMode ) )
        stf.WriteLine( '        )' )



########################################
class Vertex:

        # eg vertex ( 00000000 0 0 ffffffff ff000000
        #        vertex_uvs ( 1 0 )
        #               )

        def __init__( self ):
                self.iPoint = 0
                self.iNormal = 0
                self.iUVs = []  #TODO multiple UV's
                self.Color1 = 0xffffffff
                self.Color2 = 0xff000000


        def Write( self, stf ):
                stf.WriteLine( '                                vertex ( 00000000 {0} {1} {2:08X} {3:08X}'.format(self.iPoint,self.iNormal,self.Color1, self.Color2 ) )
                stf.Write( '                                    vertex_uvs ( {0}'.format( len(self.iUVs) ) )
                for eachiUV in self.iUVs:
                    stf.Write( ' {0}'.format(eachiUV))
                stf.WriteLine( ' )' )
                stf.WriteLine( '                                )')



########################################

class Primitive:

        def __init__( self ):
                self.iPrimState = 0
                self.Triangles = []
                self.iNormals = []


        def Write( self, stf, indexOffset ):
                stf.WriteLine( '                                indexed_trilist (' )

                stf.Write( '                                    vertex_idxs ( {0} '.format( len(self.Triangles) * 3) )
                linecount = 0
                for eachTriangle in self.Triangles:
                        for eachIndex in eachTriangle:
                                stf.Write( '{0} '.format( eachIndex + indexOffset ) )
                                linecount += 1
                                if linecount > 100:
                                        linecount = 0
                                        stf.WriteLine( '' )
                                        stf.Write( '                                    ')
                stf.WriteLine( ')') #vertex_idxs

                stf.Write( '                                    normal_idxs ( {0} '.format( len(self.Triangles)) )
                linecount = 0
                for i in self.iNormals:
                            stf.Write( '{0} 3 '.format( i ) )
                            linecount += 1
                            if linecount > 100:
                                    linecount = 0
                                    stf.WriteLine( '' )
                                    stf.Write( '                                    ')
                stf.WriteLine( ')') #normal_idxs

                stf.Write( '                                    flags ( {0} '.format( len(self.Triangles)) )
                linecount = 0
                for i in self.iNormals:
                            stf.Write( '00000000 ' )
                            linecount += 1
                            if linecount > 100:
                                    linecount = 0
                                    stf.WriteLine( '' )
                                    stf.Write( '                                    ')
                stf.WriteLine( ')') #flags

                stf.WriteLine( '                                )') #indexed_trilist


########################################
class GeometryInfoPerMatrix:

        def __init__( self, ShapeVertexStatesCount ):
            self.PrimitivesCount = 0
            self.TrianglesCount = 0
            self.VerticesCount = 0
            self.VertexStatesCount = 0
            self.VertexStatesUsed = []
            for i in range(0,ShapeVertexStatesCount):
                self.VertexStatesUsed.append( False )


########################################
class VertexSet:

        def __init__( self ):
                self.Vertices = []
                self.iStart = 0     # first vertex used by this set
                self.index = {}     # not exported, keyed on iPoint, list of iVertex referencing that point


########################################
class SubObject:


        def __init__( self, parent ):
                self.VertexSets = []
                self.Primitives = []
                self.DistanceLevel = parent
                self.Flags = '00000400 -1 -1 000001d2 000001c4'
                self.Priority = 0       # sub_objects are sorted by this number, 0 comes first
                self.iHierarchy = 0     # not exported, see HierarchyOptimization
                self.sequence = len( self.DistanceLevel.SubObjects )  # not exported, for debugging


        def Write( self, stf ):
                stf.WriteLine( '                        sub_object (' )
                self.WriteSubObjectHeader( stf )
                self.WriteVertices( stf )
                self.WriteVertexSets( stf )
                self.WritePrimitives( stf )
                stf.WriteLine( '                        )') #sub_object
                return


        def WriteSubObjectHeader( self, stf ):
                stf.WriteLine( '                            sub_object_header ( ' + self.Flags )
                self.WriteSubObjectGeometryInfo( stf )
                self.WriteSubObjectShaders( stf )
                self.WriteSubObjectLightConfigs( stf )
                self.WriteSubObjectID( stf )
                stf.WriteLine( '                            )')


        def WriteSubObjectGeometryInfo( self, stf ):
                shape = self.DistanceLevel.LodControl.Shape
                # Set up data collection array and initialize
                matrixInfo = []
                for i in range(0,len(shape.Matrices) ):
                        matrixInfo.append( GeometryInfoPerMatrix( len(shape.VertexStates) ))
                #Scan all geometry and accumulate the statistics per matrix
                for primitive in self.Primitives:
                        primState = shape.PrimStates[primitive.iPrimState]
                        vertexState = shape.VertexStates[primState.iVertexState]
                        iMatrix = vertexState.iMatrix
                        matrixInfo[iMatrix].PrimitivesCount += 1
                        matrixInfo[iMatrix].TrianglesCount += len(primitive.Triangles)
                        matrixInfo[iMatrix].VerticesCount += len(primitive.Triangles) * 3
                        matrixInfo[iMatrix].VertexStatesUsed[primState.iVertexState] = True
                # Calculate VertexStates (txLightCmds) per matrix
                for i in range( 0, len(matrixInfo) ):
                        matrixInfo[i].VertexStatesCount = 0
                        for b in matrixInfo[i].VertexStatesUsed:
                                if b : matrixInfo[i].VertexStatesCount += 1
                # Now update the summary data
                # Calculate FaceNormals
                faceNormalsCount = 0
                for primitive in self.Primitives:
                        faceNormalsCount += len(primitive.Triangles)
                # Calculate number of vtx_states used by primitives in this sub_objects
                vertexStatesCount = 0
                for eachVertexSet in self.VertexSets:
                    if len(eachVertexSet.Vertices)>0:
                        vertexStatesCount += 1
                # Calculate number of vertices (VertIdxs) in all the vertex_idxs statements ( 3 x FaceNormals )
                verticesCount = faceNormalsCount * 3
                # Calculate Trilists - number of indexed_trilist statements ( in all the files I've seen, all primitives are trilists )
                trilistsCount = len(self.Primitives)
                # UNKNOWN use - NodeTxLightCmds, LineListIdxs, NodeXTrilistIdxs, LineLists, PtLists , NodeXTrilists - always seems to be 0
                stf.WriteLine( '                                geometry_info ( {0} {1} 0 {2} 0 0 {3} 0 0 0'.format(faceNormalsCount,vertexStatesCount,verticesCount,trilistsCount))
                # Write geometry nodes
                # Create a new empty geometry node map and geometry nodes array
                geometryNodeMap = []
                geometryNodeCount = 0
                for i in range( 0, len( shape.Matrices) ):
                        geometryNodeMap.append(-1)  # initialize to -1's
                        if matrixInfo[i].PrimitivesCount > 0:
                                geometryNodeCount += 1
                # Populate the new  geometry_node_map and write out the geometry_nodes
                stf.WriteLine( '                                    geometry_nodes ( {0}'.format(geometryNodeCount))
                iGeometryNode = 0
                for iMatrix in range( 0, len(shape.Matrices)):
                        matrix_info = matrixInfo[iMatrix]
                        if matrix_info.PrimitivesCount > 0:
                                stf.WriteLine( '                                        geometry_node ( {0} 0 0 0 0'.format(matrix_info.VertexStatesCount))
                                stf.WriteLine( '                                            cullable_prims ( {0} {1} {2} )'.format(matrix_info.PrimitivesCount,matrix_info.TrianglesCount,matrix_info.VerticesCount))
                                stf.WriteLine( '                                        )')
                                geometryNodeMap[iMatrix] = iGeometryNode
                                iGeometryNode += 1
                stf.WriteLine( '                                    )')
                # Write geometry node map
                stf.Write( '                                    geometry_node_map ( {0} '.format(len(shape.Matrices)))
                for iGeometryNode in geometryNodeMap:
                        stf.Write( '{0} '.format( iGeometryNode) )
                stf.WriteLine( ')' ) #geometry_node_map
                stf.WriteLine( '                                )') #geometry_info
                return

        def WriteSubObjectShaders( self, stf ):
                shape = self.DistanceLevel.LodControl.Shape
                subObjectShaders = set()
                for eachPrimitive in self.Primitives:
                        primState = shape.PrimStates[eachPrimitive.iPrimState]
                        subObjectShaders |= set([primState.iShader])
                stf.Write( '                                subobject_shaders ( {0} '.format(len(subObjectShaders) ) )
                for iShader in subObjectShaders:
                        stf.Write( '{0} '.format( iShader ) )
                stf.WriteLine( ')' )

        def WriteSubObjectLightConfigs( self, stf ):
                shape = self.DistanceLevel.LodControl.Shape
                subObjectLightConfigs = set()
                for primitive in self.Primitives:
                        primState = shape.PrimStates[primitive.iPrimState]
                        subObjectLightConfigs |= set([primState.iLightConfig])
                stf.Write( '                                subobject_light_cfgs ( {0} '.format(len(subObjectLightConfigs) ) )
                for iLightConfig in subObjectLightConfigs:
                        stf.Write( '{0} '.format( iLightConfig ) )
                stf.Write( ')' )

        def WriteSubObjectID( self, stf ):
                stf.WriteLine( ' 0' )  # [:uint,SubObjID]

        def WriteVertices( self, stf ):  # and set start location for vertex_set's
                # count the vertices
                count = 0
                for vertexSet in self.VertexSets:
                        count += len( vertexSet.Vertices )
                stf.WriteLine( '                            vertices ( {0}'.format(count))
                # write out the vertices
                iStart = 0
                for vertexSet in self.VertexSets:
                    vertexSet.iStart = iStart
                    for vertex in vertexSet.Vertices:
                        vertex.Write( stf )
                    iStart += len( vertexSet.Vertices )
                stf.WriteLine( '                            )') # vertices


        def WriteVertexSets( self, stf ):
                # count the vertex sets
                count = 0
                for vertexSet in self.VertexSets:
                        if len( vertexSet.Vertices ) > 0:
                                count += 1
                stf.WriteLine( '                            vertex_sets ( {0}'.format(count) )

                # write out the vertex sets
                for i in range( 0, len( self.VertexSets ) ):
                        vertexSet = self.VertexSets[i]
                        if len( vertexSet.Vertices ) > 0:
                                stf.WriteLine( '                                vertex_set ( {0} {1} {2} )'.format(i,vertexSet.iStart,len(vertexSet.Vertices)))

                stf.WriteLine( '                            )' ) #vertex_sets
                return


        def WritePrimitives( self,stf ):
                shape = self.DistanceLevel.LodControl.Shape
                print ("Writing primitives")
                # determine count
                count = 0
                iPrimState = -1
                for eachPrimitive in self.Primitives:
                        count += 1
                        if eachPrimitive.iPrimState != iPrimState:
                                iPrimState = eachPrimitive.iPrimState
                                count += 1
                stf.WriteLine( '                            primitives ( {0}'.format(count))

                # and write out the primitives
                iPrimState = -1
                for eachPrimitive in self.Primitives:
                        if eachPrimitive.iPrimState != iPrimState:
                                iPrimState = eachPrimitive.iPrimState
                                stf.WriteLine( '                                prim_state_idx ( {0} )'.format( iPrimState ) )
                        primState = shape.PrimStates[iPrimState]
                        vertexSet = self.VertexSets[ primState.iVertexState]
                        eachPrimitive.Write( stf, vertexSet.iStart )

                stf.WriteLine( '                            )' ) # primitives






#######################################

class DistanceLevel:

        #hierarchy
        #dlevel_selection

        def __init__(self,parent):
                self.LodControl = parent
                self.SubObjects = []
                self.Selection = 0      # maximum distance this distance level is visible
                self.Hierarchy = []


        def Write( self, stf ):
                stf.WriteLine( '                distance_level (' )
                print ("Writing distance level")

                self.WriteHeader( stf )

                count = len( self.SubObjects )
                stf.WriteLine( '                    sub_objects ( {0}'.format(count))
                for i in range( 0,count):
                    self.SubObjects[i].Write(stf)
                stf.WriteLine( '                    )')

                stf.WriteLine( '                )')

        def WriteHeader( self, stf ):
                stf.WriteLine( '                    distance_level_header (' )
                stf.WriteLine( '                        dlevel_selection ( {0} )'.format( self.Selection ) )

                count = len( self.Hierarchy )
                stf.Write( '                        hierarchy ( {0} '.format( count ) )
                for i in range( 0,count ):
                    stf.Write( '{0} '.format( self.Hierarchy[i] ) )
                stf.WriteLine( ')')

                stf.WriteLine( '                    )' )


########################################

class LodControl:

        def __init__( self, parent ):
                self.Shape = parent
                self.DistanceLevels = []


        def Write( self, stf ):
                stf.WriteLine( '        lod_control (' )
                stf.WriteLine( '            distance_levels_header ( 0 )' )

                count = len( self.DistanceLevels )
                stf.WriteLine( '            distance_levels ( {0}'.format(count))
                for i in range(0,count):
                    self.DistanceLevels[i].Write(stf)
                stf.WriteLine( '            )')

                stf.WriteLine( '        )')

########################################

class RotationKey:   #key

    def __init__(self ):
        self.Frame = 0
        self.X = 0
        self.Y = 0
        self.Z = 0
        self.W = 0


    def Write( self, stf ):

        stf.WriteLine( '                            slerp_rot ( {0} {1} {2} {3} {4} )'\
                .format( int(self.Frame), round(self.X,8), round(self.Y,8), round(self.Z,8), round(self.W,8) ))  # note frame must be an int for ffeditc_unicode to compress it properly


########################################

class TCBRotationKey:    #key

    def __init__(self ):
        self.Frame = 0
        self.X = 0
        self.Y = 0
        self.Z = 0
        self.W = 0
        self.Tension =  0
        self.Continuity =  0
        self.Bias =  0
        self.In =  0
        self.Out =  0


    def Write( self, stf ):

        stf.WriteLine( '                            tcb_key ( {0} {1} {2} {3} {4} {5} {6} {7} {8} {9} )'\
                .format( int(self.Frame), self.X, self.Y, self.Z, self.W, self.Tension, self.Continuity, self.Bias, self.In, self.Out ))

########################################

class LinearKey:   # key

    def __init__(self ):
        self.Frame = 0
        self.X = 0
        self.Y = 0
        self.Z = 0


    def Write( self, stf ):

        stf.WriteLine( '                            linear_key ( {0} {1} {2} {3} )'\
                .format( int(self.Frame), round(self.X,8), round(self.Y,8),round( self.Z,8) ))

########################################

class PositionController:   # controller

    def __init__( self ):
        self.Keys = []


    def Write( self, stf ):

        stf.WriteLine('                     linear_pos ( {0}'.format(len(self.Keys)))
        for eachKey in self.Keys:
            eachKey.Write( stf )
        stf.WriteLine('                     )')



########################################

class RotationController:     # controller

    def __init__( self ):
        self.Keys = []


    def Write( self, stf ):

        stf.WriteLine('                     tcb_rot ( {0}'.format(len(self.Keys)))
        for eachKey in self.Keys:
            eachKey.Write( stf )
        stf.WriteLine('                     )')

########################################

class AnimationNode:

        def __init__( self ):
            self.Label = None
            self.Controllers = []


        def Write( self, stf ):
            stf.WriteLine( '                anim_node {0} ('.format( self.Label ) )
            stf.WriteLine( '                    controllers ( {0}'.format( len(self.Controllers) ) )
            for eachController in self.Controllers:
                eachController.Write( stf )
            stf.WriteLine( '                    )' )
            stf.WriteLine( '                )' )

########################################

class Animation:

        def __init__( self ):
            self.FrameCount = 0
            self.FrameRate = 30
            self.AnimationNodes = []


        def Write( self, stf ):
            stf.WriteLine( '        animation ( {0} {1}'.format( int(self.FrameCount), self.FrameRate) )
            stf.WriteLine( '            anim_nodes ( {0}'.format( len(self.AnimationNodes) ) )
            for eachAnimationNode in self.AnimationNodes:
                eachAnimationNode.Write( stf )
            stf.WriteLine( '            )')
            stf.WriteLine( '        )' )


########################################

class Shape:


        def __init__( self ):
                self.Volumes = []
                self.Shaders = []
                self.Filters = []
                self.Points = []
                self.UVPoints = []
                self.Normals = []
                self.Matrices = []
                self.Images = []
                self.Textures = []
                self.Colors = []
                self.LightMaterials = []
                self.LightConfigs = []
                self.VertexStates = []
                self.PrimStates = []
                self.LodControls = []
                self.Animations = []



        def Write( self, filepath ):
                stf = STFWriter( filepath, CompressShape )
                stf.WriteLine( 'SIMISA@@@@@@@@@@JINX0s1t______\r\n' )
                stf.WriteLine( 'shape (' )
                stf.WriteLine( '    shape_header ( 00000000 00000000 )' )
                self.WriteVolumes( stf )
                self.WriteShaders( stf )
                self.WriteFilters( stf )
                self.WritePoints( stf )
                self.WriteUVPoints( stf )
                self.WriteNormals( stf )
                self.WriteSortVectors( stf )
                self.WriteColours( stf )
                self.WriteMatrices( stf )
                self.WriteImages(stf)
                self.WriteTextures(stf )
                self.WriteLightMaterials(stf)
                self.WriteLightConfigs( stf )
                self.WriteVertexStates(stf)
                self.WritePrimStates(stf)
                self.WriteLodControls(stf)
                self.WriteAnimations(stf)
                stf.WriteLine( ')' )
                stf.Close()

        def WriteVolumes( self, stf ):
                print ("Writing volumes")
                count = len( self.Volumes )
                stf.WriteLine( '    volumes ( {0}'.format(count) )
                for i in range( 0,count):
                    self.Volumes[i].Write( stf )
                stf.WriteLine( '    )' )

        def WriteShaders( self, stf ):
                print ("Writing shader names")
                count = len( self.Shaders )
                stf.WriteLine( '    shader_names ( {0}'.format( count ))
                for i in range( 0, count ):
                    stf.WriteLine( '        named_shader ( {0} )'.format( self.Shaders[i] ))
                stf.WriteLine( '    )')

        def WriteFilters( self, stf ):
                print ("Writing texture filter names")
                count = len( self.Filters )
                stf.WriteLine( '    texture_filter_names ( {0}'.format(count))
                for i in range( 0, count ):
                    stf.WriteLine( '        named_filter_mode ( {0} )'.format( self.Filters[i]))
                stf.WriteLine( '    )')


        def WritePoints( self, stf ):
                print ("Writing points")
                count =  len( self.Points )
                stf.WriteLine( '    points ( {0}'.format(count) )
                for i in range( 0, count ):
                    p = self.Points[i]
                    stf.WriteLine( '        point ( {0} {1} {2} )'.format(round(p[0],6),round(p[1],6),round(p[2],6) ) )
                stf.WriteLine( '    )' )


        def WriteUVPoints( self, stf ):
                print ("Writing uv points")
                count =  len( self.UVPoints )
                stf.WriteLine( '    uv_points ( {0}'.format(count) )
                for i in range( 0, count ):
                    p = self.UVPoints[i]
                    stf.WriteLine( '        uv_point ( {0} {1} )'.format(round(p[0],6),round(p[1],6)) )
                stf.WriteLine( '    )' )


        def WriteNormals( self, stf ):
                print ("Writing normals")
                count =  len( self.Normals )
                stf.WriteLine( '    normals ( {0}'.format(count) )
                for i in range( 0, count ):
                    p = self.Normals[i]
                    stf.WriteLine( '        vector ( {0} {1} {2} )'.format(round(p[0],6),round(p[1],6),round(p[2],6) ) )
                stf.WriteLine( '    )' )

        def WriteSortVectors( self, stf ):
                stf.WriteLine( '    sort_vectors ( 1' )
                stf.WriteLine( '    	vector ( 0 0 0 )' )
                stf.WriteLine( '    )' )


        def WriteMatrices( self, stf ):
                print ("Writing matrices")
                count = len( self.Matrices )
                stf.WriteLine( '    matrices ( {0}'.format( count ) )
                for i in range( 0,count):
                    self.Matrices[i].Write( stf )
                stf.WriteLine( '    )' )

        def WriteImages( self, stf ):
                print ("Writing image names")
                count = len( self.Images )
                stf.WriteLine( '    images ( {0}'.format(count))
                for i in range(0,count):
                    imageFileName = self.Images[i]
                    if imageFileName.count( ' ' ) == 0:   #only use quotes when spaces exist in name for SVIEW compatibility
                        stf.WriteLine( '        image ( {0} )'.format( imageFileName ) )
                    else:
                        stf.WriteLine( '        image ( "{0}" )'.format( imageFileName ) )
                stf.WriteLine( '    )' )

        def WriteTextures( self, stf ):
                print ("Writing textures")
                count = len( self.Textures )
                stf.WriteLine( '    textures ( {0}'.format(count))
                for i in range(0,count):
                    self.Textures[i].Write(stf)
                stf.WriteLine( '    )' )

        def WriteColours( self, stf ):
                count = len( self.Colors )
                stf.WriteLine( '    colours ( {0}'.format( count) )
                for i in range( 0, count ):
                    c = self.Colors[i]              # a r g b
                    stf.WriteLine( '        colour ( {0} {1} {2} {3} )'.format( c[0],c[1],c[2],c[3] ) )
                stf.WriteLine( '    )' )

        def WriteLightMaterials( self, stf ):
                count = len( self.LightMaterials )
                stf.WriteLine( '    light_materials ( {0}'.format( count) )
                for i in range( 0, count ):
                    m = self.LightMaterials[i]
                    stf.WriteLine( '        light_material ( 00000000 {0} {1} {2} {3} {4} )'.format( m[0],m[1],m[2],m[3],m[4] ) )
                stf.WriteLine( '    )' )


        def WriteLightConfigs( self, stf ):
                print( "Writing light configs" )
                count = len( self.LightConfigs )
                stf.WriteLine( '    light_model_cfgs ( {0}'.format(count))
                for i in range( 0,count ):
                    self.LightConfigs[i].Write(stf)
                stf.WriteLine( '    )')


        def WriteVertexStates( self, stf ):
                print ("Writing vertex states")
                count = len( self.VertexStates )
                stf.WriteLine( '    vtx_states ( {0}'.format(count))
                for i in range( 0,count):
                    self.VertexStates[i].Write( stf )
                stf.WriteLine( '    )')


        def WritePrimStates( self, stf ):
                print ("Writing prim states")
                count = len( self.PrimStates )
                stf.WriteLine( '    prim_states ( {0}'.format(count))
                for i in range( 0,count ):
                    self.PrimStates[i].Write(stf)
                stf.WriteLine( '    )')

        def WriteLodControls(self, stf ):
                count = len( self.LodControls )
                stf.WriteLine( '    lod_controls ( {0}'.format( count ) )
                for i in range(0,count):
                    self.LodControls[i].Write(stf)
                stf.WriteLine( '    )')



        def WriteAnimations(self, stf ):
                count = len( self.Animations )
                if count > 0:    # ShapeViewer crashes if you have animations( 0 )
                    stf.WriteLine( '    animations ( {0}'.format( count ) )
                    for i in range(0,count):
                        self.Animations[i].Write(stf)
                    stf.WriteLine( '    )')

'''
************************* end library *******************************
'''


if __name__ == "__main__":
   unregister()
   register()

#   print( "START" )
#   ExportShapeFile( 'MAIN', r'C:\MSTS\GLOBAL\SHAPES\LPSTrack100m.s' ) #r'c:\users\wayne\desktop\out.s' ) #
#   print( "DONE" )


