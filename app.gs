// Google Apps Script para integración con Python Robot - Sistema Checklist IPE
// Maneja la inserción de imágenes y creación de plantillas mensuales para múltiples plantillas

const CONFIG = {
  TIMEOUT: 30000,
  RETRY_ATTEMPTS: 3
};

function doPost(e) {
  try {
    let data;

    // Intentar leer payload multipart/form-data (Estrategia Firewall Bypass)
    if (e.parameter && e.parameter.payload) {
      console.log('Recibido payload via Form Form-Data/URL-Encoded');
      try {
        data = JSON.parse(e.parameter.payload);
      } catch (e) {
        console.error('Error al parsear payload de formulario:', e);
        throw new Error('Payload JSON inválido en parámetro de formulario');
      }
    }
    // Intentar leer body raw (Estrategia tradicional)
    else if (e.postData && e.postData.contents) {
      console.log('Recibido payload via Raw Body');
      data = JSON.parse(e.postData.contents);
    }
    else {
      throw new Error('No se encontraron datos (ni raw body ni form payload)');
    }

    console.log('Datos procesados:', JSON.stringify(data));

    if (data.action === 'insert_images') {
      return handleInsertImages(data);
    } else if (data.action === 'create_monthly_template') {
      return handleCreateMonthlyTemplate(data);
    } else if (data.action === 'debug_folder') {
      return handleDebugFolder(data);
    } else if (data.action === 'send_reminder_email') {
      return handleSendReminderEmail(data);
    } else if (data.action === 'test_connection') {
      return ContentService.createTextOutput(JSON.stringify({
        success: true,
        message: 'Conexión exitosa con Apps Script',
        timestamp: new Date().toISOString()
      })).setMimeType(ContentService.MimeType.JSON);
    } else {
      return ContentService.createTextOutput(JSON.stringify({
        success: false,
        error: 'Acción no reconocida'
      })).setMimeType(ContentService.MimeType.JSON);
    }
  } catch (error) {
    console.error('Error en doPost:', error);
    return ContentService.createTextOutput(JSON.stringify({
      success: false,
      error: 'Error al procesar la solicitud: ' + error.message
    })).setMimeType(ContentService.MimeType.JSON);
  }
}

function handleDebugFolder(data) {
  try {
    console.log('Debug de carpeta solicitado');

    // Usar el parent_folder_id de los datos recibidos o el configurado por defecto
    const parentFolderId = data.parent_folder_id || '1qwFEbCD5Llm_wl38Vaz6U4-lrKp-CWmh';

    // Obtener carpeta padre
    const parentFolder = DriveApp.getFolderById(parentFolderId);
    if (!parentFolder) {
      return ContentService.createTextOutput(JSON.stringify({
        success: false,
        error: 'No se pudo encontrar la carpeta padre'
      })).setMimeType(ContentService.MimeType.JSON);
    }

    console.log('Carpeta padre encontrada:', parentFolder.getName());

    // Listar archivos en la carpeta padre
    const files = parentFolder.getFiles();
    const fileList = [];

    while (files.hasNext()) {
      const file = files.next();
      fileList.push({
        name: file.getName(),
        id: file.getId(),
        type: file.getMimeType(),
        url: file.getUrl()
      });
    }

    // Listar carpetas en la carpeta padre
    const folders = parentFolder.getFolders();
    const folderList = [];

    while (folders.hasNext()) {
      const folder = folders.next();
      folderList.push({
        name: folder.getName(),
        id: folder.getId(),
        url: folder.getUrl()
      });
    }

    return ContentService.createTextOutput(JSON.stringify({
      success: true,
      parent_folder: {
        name: parentFolder.getName(),
        id: parentFolder.getId(),
        url: parentFolder.getUrl()
      },
      files: fileList,
      folders: folderList
    })).setMimeType(ContentService.MimeType.JSON);

  } catch (error) {
    console.error('Error en handleDebugFolder:', error);
    return ContentService.createTextOutput(JSON.stringify({
      success: false,
      error: 'Error al debuggear carpeta: ' + error.message
    })).setMimeType(ContentService.MimeType.JSON);
  }
}

function handleInsertImages(data) {
  try {
    console.log('Procesando inserción de imágenes');

    const templateName = data.template_name;
    const monthYear = data.month_year;
    const imagesData = data.images_data || [];

    // Obtener configuración de la plantilla desde los datos
    const templateConfig = data.template_config || {};
    const parentFolderId = templateConfig.parent_folder_id || '1qwFEbCD5Llm_wl38Vaz6U4-lrKp-CWmh';
    const copyNameFormat = templateConfig.copy_name_format || 'Checklist IPE - IRD (MM.YYYY)';

    console.log('Configuración de plantilla:', {
      templateName,
      monthYear,
      parentFolderId,
      copyNameFormat
    });

    // Buscar o crear spreadsheet mensual
    const spreadsheet = findOrCreateMonthlySpreadsheet(templateName, monthYear, parentFolderId, copyNameFormat);

    if (!spreadsheet) {
      return ContentService.createTextOutput(JSON.stringify({
        success: false,
        error: 'No se pudo encontrar o crear la plantilla'
      })).setMimeType(ContentService.MimeType.JSON);
    }

    const results = [];

    // Procesar cada imagen
    for (const imgData of imagesData) {
      try {
        const result = insertImageToSheet(
          spreadsheet,
          imgData.sheet_name,
          imgData.cell_position,
          imgData.image_data,
          imgData.description,
          imgData.url,
          monthYear,
          templateConfig
        );
        results.push(result);
      } catch (error) {
        console.error('Error al insertar imagen:', error);
        results.push({
          success: false,
          error: error.message
        });
      }
      
      // [MEJORA] Pausa de seguridad entre imágenes para evitar Rate Limiting
      // Esto ayuda a prevenir que Apps Script falle y use el fallback de links
      Utilities.sleep(2000); 
    }

    const response = {
      success: true,
      spreadsheet_url: spreadsheet.getUrl(),
      spreadsheet_name: spreadsheet.getName(),
      results: results
    };

    // Enviar correo de confirmación
    console.log('📧 Intentando enviar correo de confirmación...');
    console.log('📧 Email config recibido:', JSON.stringify(data.email_config));

    let emailSent = false;
    let emailError = null;

    // [MEJORA] Validar flag 'skip_email' para no enviar correos en cada petición individual
    if (data.skip_email === true) {
      console.log('Skipping validation email as requested (skip_email=true)');
    } else {
      try {
        if (data.email_config && data.email_config.recipients && data.email_config.recipients.length > 0) {
          console.log('📧 Configuración de correo válida, enviando...');
          sendConfirmationEmail(templateConfig, monthYear, response, data.email_config);
          emailSent = true;
          console.log('📧 Correo de confirmación enviado exitosamente');
        } else {
          console.warn('⚠️ No hay configuración de correo válida');
          emailError = 'No hay destinatarios configurados';
        }
      } catch (error) {
        console.error('❌ Error al enviar correo de confirmación:', error);
        emailError = error.message;
        // No fallar la operación principal por un error en el correo
      }
    }


    // Agregar información del correo a la respuesta
    response.email_sent = emailSent;
    if (emailError) {
      response.email_error = emailError;
    }

    return ContentService.createTextOutput(JSON.stringify(response))
      .setMimeType(ContentService.MimeType.JSON);

  } catch (error) {
    console.error('Error en handleInsertImages:', error);
    return ContentService.createTextOutput(JSON.stringify({
      success: false,
      error: 'Error al procesar imágenes: ' + error.message
    })).setMimeType(ContentService.MimeType.JSON);
  }
}

function handleCreateMonthlyTemplate(data) {
  try {
    const baseTemplateName = data.base_template_name;
    const monthYear = data.month_year;
    const templateConfig = data.template_config || {};
    const parentFolderId = templateConfig.parent_folder_id || '1qwFEbCD5Llm_wl38Vaz6U4-lrKp-CWmh';
    const copyNameFormat = templateConfig.copy_name_format || 'Checklist IPE - IRD (MM.YYYY)';

    const result = createMonthlySpreadsheet(baseTemplateName, monthYear, parentFolderId, copyNameFormat);

    return ContentService.createTextOutput(JSON.stringify(result))
      .setMimeType(ContentService.MimeType.JSON);

  } catch (error) {
    console.error('Error en handleCreateMonthlyTemplate:', error);
    return ContentService.createTextOutput(JSON.stringify({
      success: false,
      error: 'Error al crear plantilla mensual: ' + error.message
    })).setMimeType(ContentService.MimeType.JSON);
  }
}

function handleSendReminderEmail(data) {
  try {
    console.log('Procesando envío de correo de recordatorio');
    
    const params = data.params || {};
    const result = sendReminderEmail(params);
    
    return ContentService.createTextOutput(JSON.stringify(result))
      .setMimeType(ContentService.MimeType.JSON);
      
  } catch (error) {
    console.error('Error en handleSendReminderEmail:', error);
    return ContentService.createTextOutput(JSON.stringify({
      success: false,
      error: 'Error al enviar correo de recordatorio: ' + error.message
    })).setMimeType(ContentService.MimeType.JSON);
  }
}

function findOrCreateMonthlySpreadsheet(templateName, monthYear, parentFolderId, copyNameFormat) {
  try {
    console.log('Buscando plantilla mensual para:', templateName, monthYear);

    // Generar nombre esperado del spreadsheet usando el formato dinámico
    const expectedName = generateCopyName(copyNameFormat, monthYear);
    console.log('Nombre esperado:', expectedName);

    // Extraer año del monthYear
    const year = monthYear.split('.')[1]; // Extraer año de "07.2025"

    // Obtener carpeta padre por ID
    const parentFolder = DriveApp.getFolderById(parentFolderId);
    if (!parentFolder) {
      console.error('No se pudo encontrar la carpeta padre con ID:', parentFolderId);
      return null;
    }

    console.log('Carpeta padre encontrada:', parentFolder.getName());

    // Buscar o crear carpeta del año
    const yearFolder = findOrCreateSubfolder(parentFolder, year);
    if (!yearFolder) {
      console.error('No se pudo encontrar o crear la carpeta del año:', year);
      return null;
    }

    // Buscar spreadsheet en la carpeta del año
    let spreadsheet = findSpreadsheetByName(expectedName, yearFolder.getId());

    if (spreadsheet) {
      console.log('Plantilla mensual encontrada:', spreadsheet.getName());
      return spreadsheet;
    }

    // Si no existe, crear una nueva
    console.log('Creando nueva plantilla mensual...');
    const result = createMonthlySpreadsheet(templateName, monthYear, parentFolderId, copyNameFormat);

    if (result.success) {
      console.log('Plantilla creada exitosamente:', result.spreadsheet_name);
      return SpreadsheetApp.openById(result.spreadsheet_id);
    } else {
      console.error('Error al crear plantilla:', result.error);
      return null;
    }

  } catch (error) {
    console.error('Error en findOrCreateMonthlySpreadsheet:', error);
    return null;
  }
}

function generateCopyName(copyNameFormat, monthYear) {
  try {
    // Extraer mes y año
    const month = monthYear.split('.')[0];
    const year = monthYear.split('.')[1];

    // Reemplazar placeholders en el formato
    let copyName = copyNameFormat
      .replace('MM', month)
      .replace('YYYY', year)
      .replace('YYYYMM', year + month);

    return copyName;
  } catch (error) {
    console.error('Error al generar nombre de copia:', error);
    // Fallback al formato original
    return `Checklist IPE - IRD (${monthYear})`;
  }
}

function createMonthlySpreadsheet(baseTemplateName, monthYear, parentFolderId, copyNameFormat) {
  try {
    console.log('Creando plantilla mensual:', baseTemplateName, monthYear);

    // Extraer año del monthYear
    const year = monthYear.split('.')[1];
    const month = monthYear.split('.')[0];

    // Obtener carpeta padre por ID
    const parentFolder = DriveApp.getFolderById(parentFolderId);
    if (!parentFolder) {
      console.error('No se pudo encontrar la carpeta padre con ID:', parentFolderId);
      return {
        success: false,
        error: `No se pudo encontrar la carpeta padre con ID: ${parentFolderId}`
      };
    }

    console.log('Carpeta padre encontrada:', parentFolder.getName());

    // Buscar o crear carpeta del año
    const yearFolder = findOrCreateSubfolder(parentFolder, year);
    if (!yearFolder) {
      console.error('No se pudo encontrar o crear la carpeta del año:', year);
      return {
        success: false,
        error: `No se pudo encontrar o crear la carpeta del año: ${year}`
      };
    }

    // Buscar la plantilla base en la carpeta padre
    const baseTemplate = findSpreadsheetByName(baseTemplateName, parentFolder.getId());

    if (!baseTemplate) {
      console.error('Plantilla base no encontrada:', baseTemplateName);
      return {
        success: false,
        error: `Plantilla base no encontrada: ${baseTemplateName}`
      };
    }

    console.log('Plantilla base encontrada:', baseTemplate.getName());

    // Crear copia con nombre dinámico
    const newName = generateCopyName(copyNameFormat, monthYear);
    const copy = DriveApp.getFileById(baseTemplate.getId()).makeCopy(newName);

    // Mover la copia a la carpeta del año
    const copyFile = DriveApp.getFileById(copy.getId());
    yearFolder.addFile(copyFile);

    // Remover de la carpeta original
    const originalParent = copyFile.getParents().next();
    originalParent.removeFile(copyFile);

    console.log('Plantilla mensual creada:', newName);

    return {
      success: true,
      spreadsheet_id: copy.getId(),
      spreadsheet_name: newName,
      spreadsheet_url: copy.getUrl()
    };

  } catch (error) {
    console.error('Error en createMonthlySpreadsheet:', error);
    return {
      success: false,
      error: 'Error al crear plantilla mensual: ' + error.message
    };
  }
}

function insertImageToSheet(spreadsheet, sheetName, cellPosition, imageData, description, url, monthYear, templateConfig) {
  try {
    console.log('Insertando imagen en hoja:', sheetName, cellPosition);

    // Obtener la hoja
    const sheet = spreadsheet.getSheetByName(sheetName);
    if (!sheet) {
      console.error('Hoja no encontrada:', sheetName);
      return {
        success: false,
        sheet_name: sheetName,
        cell_position: cellPosition,
        error: `Hoja no encontrada: ${sheetName}`
      };
    }

    // Decodificar imagen
    const imageBytes = Utilities.base64Decode(imageData);
    const blob = Utilities.newBlob(imageBytes, 'image/png', 'captura.png');

    // Obtener posición de celda
    const cell = sheet.getRange(cellPosition);
    const column = cell.getColumn();
    const row = cell.getRow();

    try {
      // Intentar insertar imagen directamente
      const insertedImage = sheet.insertImage(blob, column, row);

      // [MEJORA] Detectar si es una imagen "Larga" (Tira vertical)
      // Si la altura es mayor que el ancho (ratio > 1.2), preservamos el aspect ratio
      // Esto evita que las listas largas se "aplasten" en un cuadro de 300px
      const originalW = insertedImage.getWidth();
      const originalH = insertedImage.getHeight();
      const isLongImage = (originalH / originalW) > 1.2;

      // Ajustar tamaño si se especifica en la configuración
      if (templateConfig.sheets && templateConfig.sheets[sheetName] &&
        templateConfig.sheets[sheetName].image_positions) {
        // Buscar la configuración de tamaño para esta posición
        for (const [positionKey, positionConfig] of Object.entries(templateConfig.sheets[sheetName].image_positions)) {
          if (positionConfig.cell === cellPosition && positionConfig.size) {
            const configWidth = positionConfig.size.width || 400;
            const configHeight = positionConfig.size.height || 300;
            
            if (isLongImage) {
               console.log('🦒 Imagen larga detectada (' + originalW + 'x' + originalH + '). Ajustando altura proporcional.');
               // Fijar el ancho al de la configuración, pero dejar que la altura crezca lo que necesite
               const ratio = originalH / originalW;
               const proportionalHeight = Math.round(configWidth * ratio);
               
               insertedImage.setWidth(configWidth);
               insertedImage.setHeight(proportionalHeight); // Altura dinámica
            } else {
               // Imagen normal: respetar dimensiones fijas de config (cuadro)
               insertedImage.setWidth(configWidth);
               insertedImage.setHeight(configHeight);
            }
            break;
          }
        }
      }

      console.log('Imagen insertada directamente en la hoja correctamente');

      return {
        success: true,
        sheet_name: sheetName,
        cell_position: cellPosition,
        image_url: url,
        message: 'Imagen insertada directamente en la hoja correctamente'
      };

    } catch (imageError) {
      console.warn('Error al insertar imagen directamente, intentando con hipervínculo:', imageError);

      // Fallback: insertar como hipervínculo
      const imageUrl = `=IMAGE("${url}")`;
      cell.setFormula(imageUrl);

      return {
        success: true,
        sheet_name: sheetName,
        cell_position: cellPosition,
        image_url: url,
        message: 'Imagen insertada como hipervínculo'
      };
    }

  } catch (error) {
    console.error('Error en insertImageToSheet:', error);
    return {
      success: false,
      sheet_name: sheetName,
      cell_position: cellPosition,
      error: 'Error al insertar imagen: ' + error.message
    };
  }
}

function createRepositoryFolderStructure(year, month, templateConfig) {
  try {
    console.log('Creando estructura de carpetas del repositorio');

    const parentFolderId = templateConfig.parent_folder_id || '1qwFEbCD5Llm_wl38Vaz6U4-lrKp-CWmh';
    const repositoryFolderName = templateConfig.repository_folder_name || 'Repositorio';

    // Obtener carpeta padre
    const parentFolder = DriveApp.getFolderById(parentFolderId);
    if (!parentFolder) {
      console.error('No se pudo encontrar la carpeta padre');
      return null;
    }

    // Buscar o crear carpeta Repositorio
    const repositoryFolder = findOrCreateSubfolder(parentFolder, repositoryFolderName);
    if (!repositoryFolder) {
      console.error('No se pudo crear la carpeta Repositorio');
      return null;
    }

    // Buscar o crear carpeta del año
    const yearFolder = findOrCreateSubfolder(repositoryFolder, year);
    if (!yearFolder) {
      console.error('No se pudo crear la carpeta del año');
      return null;
    }

    // Buscar o crear carpeta del mes
    const monthNames = [
      'Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio',
      'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'
    ];
    const monthName = monthNames[parseInt(month) - 1];
    const monthFolder = findOrCreateSubfolder(yearFolder, monthName);

    if (!monthFolder) {
      console.error('No se pudo crear la carpeta del mes');
      return null;
    }

    console.log('Estructura de carpetas creada exitosamente');
    return monthFolder;

  } catch (error) {
    console.error('Error en createRepositoryFolderStructure:', error);
    return null;
  }
}

function findSpreadsheetByName(name, folderId = null) {
  try {
    console.log('Buscando spreadsheet:', name);

    let files;
    if (folderId) {
      const folder = DriveApp.getFolderById(folderId);
      files = folder.getFiles();
    } else {
      files = DriveApp.getFiles();
    }

    while (files.hasNext()) {
      const file = files.next();
      const fileName = file.getName();
      const mimeType = file.getMimeType();
      console.log('Archivo encontrado:', fileName, 'Tipo:', mimeType);

      // Verificar si el nombre coincide exactamente
      if (fileName === name) {
        console.log('¡Nombre coincide! Buscando:', name, 'Encontrado:', fileName);

        // Buscar tanto Google Sheets como Excel
        if (mimeType === MimeType.GOOGLE_SHEETS ||
          mimeType === 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet') {
          console.log('Spreadsheet encontrado:', fileName);

          // Si es un archivo Excel, intentar abrirlo como Google Sheets
          if (mimeType === 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet') {
            console.log('Archivo Excel detectado, intentando abrir como Google Sheets...');
            try {
              // Intentar abrir el archivo Excel como Google Sheets
              const spreadsheet = SpreadsheetApp.openById(file.getId());
              console.log('Archivo Excel abierto exitosamente como Google Sheets');
              return spreadsheet;
            } catch (error) {
              console.error('Error al abrir archivo Excel como Google Sheets:', error);
              // If it fails, try the alternative method
              try {
                const spreadsheet = SpreadsheetApp.open(file);
                console.log('Archivo Excel abierto con método alternativo');
                return spreadsheet;
              } catch (altError) {
                console.error('Error with alternative method:', altError);
                return null;
              }
            }
          } else {
            // It's a native Google Sheet
            return SpreadsheetApp.openById(file.getId());
          }
        }
      }
    }

    console.log('Spreadsheet no encontrado:', name);
    return null;

  } catch (error) {
    console.error('Error en findSpreadsheetByName:', error);
    return null;
  }
}

function findOrCreateSubfolder(parentFolder, subfolderName) {
  try {
    console.log('Buscando subcarpeta:', subfolderName);

    const folders = parentFolder.getFolders();
    while (folders.hasNext()) {
      const folder = folders.next();
      if (folder.getName() === subfolderName) {
        console.log('Subcarpeta encontrada:', subfolderName);
        return folder;
      }
    }

    console.log('Creando subcarpeta:', subfolderName);
    const newFolder = parentFolder.createFolder(subfolderName);
    console.log('Subcarpeta creada:', subfolderName);
    return newFolder;

  } catch (error) {
    console.error('Error en findOrCreateSubfolder:', error);
    return null;
  }
}

function doGet(e) {
  return ContentService.createTextOutput(JSON.stringify({
    success: true,
    message: 'Apps Script funcionando correctamente',
    timestamp: new Date().toISOString()
  })).setMimeType(ContentService.MimeType.JSON);
}

function sendConfirmationEmail(templateConfig, monthYear, response, emailConfig) {
  try {
    console.log('📧 Iniciando envío de correo de confirmación...');
    console.log('📧 Template config:', JSON.stringify(templateConfig));
    console.log('📧 Month year:', monthYear);
    console.log('📧 Response:', JSON.stringify(response));
    console.log('📧 Email config:', JSON.stringify(emailConfig));

    // Extraer información
    const templateName = templateConfig.base_template_name || 'Plantilla';
    const month = monthYear.split('.')[0];
    const year = monthYear.split('.')[1];
    const spreadsheetName = response.spreadsheet_name;
    const spreadsheetUrl = response.spreadsheet_url;

    // Contar imágenes procesadas exitosamente
    const successfulImages = response.results.filter(r => r.success).length;
    const totalImages = response.results.length;

    // Crear contenido del correo
    const subject = emailConfig.subject_template
      .replace('{template_name}', templateName)
      .replace('{month_year}', monthYear);

    const htmlBody = `
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
            .container { max-width: 600px; margin: 0 auto; padding: 20px; }
            .header { background: linear-gradient(135deg, #004481 0%, #072146 100%); color: white; padding: 20px; border-radius: 10px 10px 0 0; text-align: center; }
            .content { background: #f9f9f9; padding: 20px; border-radius: 0 0 10px 10px; }
            .success-icon { font-size: 48px; margin-bottom: 10px; }
            .details { background: white; padding: 15px; border-radius: 8px; margin: 15px 0; border-left: 4px solid #004481; }
            .detail-row { display: flex; justify-content: space-between; margin: 8px 0; }
            .detail-label { font-weight: bold; color: #004481; }
            .detail-value { color: #666; }
            .spreadsheet-link { background: #004481; color: white; padding: 12px 20px; text-decoration: none; border-radius: 5px; display: inline-block; margin: 15px 0; }
            .spreadsheet-link:hover { background: #072146; }
            .stats { display: flex; justify-content: space-around; margin: 20px 0; }
            .stat-box { text-align: center; padding: 15px; background: white; border-radius: 8px; flex: 1; margin: 0 5px; }
            .stat-number { font-size: 24px; font-weight: bold; color: #004481; }
            .stat-label { color: #666; font-size: 12px; }
            .footer { text-align: center; margin-top: 20px; color: #666; font-size: 12px; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <div class="success-icon">✅</div>
                <h1>Ejecución Completada</h1>
                <p>Sistema de Automatización Checklist IPE</p>
            </div>
            
            <div class="content">
                <h2>¡Proceso ejecutado exitosamente!</h2>
                <p>Se ha completado la ejecución del robot de captura de pantallas para la plantilla correspondiente.</p>
                
                <div class="details">
                    <div class="detail-row">
                        <span class="detail-label">Plantilla:</span>
                        <span class="detail-value">${templateName}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Período:</span>
                        <span class="detail-value">${month}/${year}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Archivo creado:</span>
                        <span class="detail-value">${spreadsheetName}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Fecha de ejecución:</span>
                        <span class="detail-value">${new Date().toLocaleString('es-ES')}</span>
                    </div>
                </div>
                
                <div class="stats">
                    <div class="stat-box">
                        <div class="stat-number">${successfulImages}</div>
                        <div class="stat-label">Imágenes procesadas</div>
                    </div>
                    <div class="stat-box">
                        <div class="stat-number">${totalImages}</div>
                        <div class="stat-label">Total de capturas</div>
                    </div>
                </div>
                
                <div style="text-align: center;">
                    <a href="${spreadsheetUrl}" class="spreadsheet-link" target="_blank">
                        📊 Ver Plantilla en Google Sheets
                    </a>
                </div>
                
                <div class="footer">
                    <p>Este correo fue generado automáticamente por el Sistema de Automatización Checklist IPE</p>
                    <p>BBVA - ${new Date().getFullYear()}</p>
                </div>
            </div>
        </div>
    </body>
    </html>
    `;

    const plainBody = `
    ${subject}

    ¡Proceso ejecutado exitosamente!

    Detalles de la ejecución:
    - Plantilla: ${templateName}
    - Período: ${month}/${year}
    - Archivo creado: ${spreadsheetName}
    - Fecha de ejecución: ${new Date().toLocaleString('es-ES')}
    - Imágenes procesadas: ${successfulImages}/${totalImages}

    Enlace a la plantilla: ${spreadsheetUrl}

    Este correo fue generado automáticamente por el Sistema de Automatización Checklist IPE
    BBVA - ${new Date().getFullYear()}
    `;

    // Usar la configuración de correos recibida como parámetro
    const recipients = emailConfig.recipients || ['nayelymaria.poma@gmail.com']; // Fallback
    const senderName = emailConfig.sender_name || 'Sistema de Automatización Checklist IPE';

    // Unir correos con comas para envío múltiple
    const recipientEmail = recipients.join(', ');

    console.log('Enviando correo a:', recipientEmail);

    // Enviar correo
    GmailApp.sendEmail(
      recipientEmail,
      subject,
      plainBody,
      {
        htmlBody: htmlBody,
        name: senderName
      }
    );

    console.log('Correo de confirmación enviado exitosamente a:', recipientEmail);
    console.log('Destinatarios:', recipients);

  } catch (error) {
    console.error('Error al enviar correo de confirmación:', error);
    throw error;
  }
}

/**
 * Verificar si un archivo o carpeta existe en Google Drive
 * @param {string} fileUrl - URL del archivo o carpeta de Google Drive
 * @return {object} Resultado de la verificación
 */
function checkFileExists(fileUrl) {
  try {
    console.log('Verificando existencia de archivo/carpeta:', fileUrl);
    
    // Extraer ID del URL
    const fileId = extractFileId(fileUrl);
    
    if (!fileId) {
      return {
        success: false,
        exists: false,
        error: 'No se pudo extraer ID del URL'
      };
    }
    
    // Intentar obtener como archivo
    try {
      const file = DriveApp.getFileById(fileId);
      return {
        success: true,
        exists: true,
        type: 'file',
        name: file.getName(),
        lastModified: file.getLastUpdated().toISOString()
      };
    } catch (fileError) {
      // Si falla como archivo, intentar como carpeta
      try {
        const folder = DriveApp.getFolderById(fileId);
        return {
          success: true,
          exists: true,
          type: 'folder',
          name: folder.getName(),
          lastModified: folder.getLastUpdated().toISOString()
        };
      } catch (folderError) {
        // No existe ni como archivo ni como carpeta
        return {
          success: true,
          exists: false
        };
      }
    }
    
  } catch (error) {
    console.error('Error en checkFileExists:', error);
    return {
      success: false,
      exists: false,
      error: error.message
    };
  }
}

/**
 * Extraer ID de archivo/carpeta de un URL de Google Drive
 * @param {string} url - URL de Google Drive
 * @return {string|null} ID extraído o null si no se pudo extraer
 */
function extractFileId(url) {
  try {
    // Patrones para extraer ID de URLs de Google Drive
    const patterns = [
      /\/folders\/([a-zA-Z0-9-_]+)/,
      /\/file\/d\/([a-zA-Z0-9-_]+)/,
      /id=([a-zA-Z0-9-_]+)/,
      /^([a-zA-Z0-9-_]+)$/  // ID directo
    ];
    
    for (const pattern of patterns) {
      const match = url.match(pattern);
      if (match && match[1]) {
        return match[1];
      }
    }
    
    return null;
  } catch (error) {
    console.error('Error al extraer ID:', error);
    return null;
  }
}

/**
 * Enviar correo de recordatorio para subir archivo
 * @param {object} params - Parámetros del correo
 * @return {object} Resultado del envío
 */
function sendReminderEmail(params) {
  try {
    console.log('Enviando correo de recordatorio:', params);
    
    const {taskName, filePath, recipient, cc, customMessage, subject} = params;
    
    if (!recipient) {
      return {
        success: false,
        error: 'No se especificó destinatario'
      };
    }
    
    // Usar asunto personalizado o generar uno por defecto
    const emailSubject = subject || `Recordatorio: Subir archivo - ${taskName}`;
    
    // Crear cuerpo del correo en HTML
    const htmlBody = `
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
            .container { max-width: 600px; margin: 0 auto; padding: 20px; }
            .header { background: linear-gradient(135deg, #004481 0%, #072146 100%); color: white; padding: 20px; border-radius: 10px 10px 0 0; text-align: center; }
            .content { background: #f9f9f9; padding: 20px; border-radius: 0 0 10px 10px; }
            .warning-icon { font-size: 48px; margin-bottom: 10px; }
            .message { background: white; padding: 15px; border-radius: 8px; margin: 15px 0; white-space: pre-wrap; }
            .footer { text-align: center; margin-top: 20px; color: #666; font-size: 12px; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <div class="warning-icon">⚠️</div>
                <h1>Recordatorio de Archivo Pendiente</h1>
                <p>Sistema de Automatización Checklist IPE</p>
            </div>
            
            <div class="content">
                <div class="message">${customMessage || 'Por favor, suba el siguiente archivo a Google Drive.'}</div>
                
                <div class="footer">
                    <p>Este correo fue generado automáticamente por el Sistema de Automatización Checklist IPE</p>
                    <p>BBVA - ${new Date().getFullYear()}</p>
                </div>
            </div>
        </div>
    </body>
    </html>
    `;
    
    // Crear cuerpo en texto plano
    const plainBody = customMessage || `
    Recordatorio: Subir archivo - ${taskName}
    
    Por favor, suba el siguiente archivo a Google Drive:
    
    Archivo/Carpeta esperado: ${filePath}
    Tarea: ${taskName}
    
    Gracias por su colaboración.
    
    Este correo fue generado automáticamente por el Sistema de Automatización Checklist IPE
    BBVA - ${new Date().getFullYear()}
    `;
    
    // Opciones de envío
    const options = {
      htmlBody: htmlBody,
      name: 'Sistema de Automatización Checklist IPE'
    };
    
    // Agregar CC si se especificó
    if (cc) {
      options.cc = cc;
    }
    
    // Enviar correo
    GmailApp.sendEmail(recipient, emailSubject, plainBody, options);
    
    console.log('Correo de recordatorio enviado exitosamente a:', recipient);
    if (cc) {
      console.log('Con copia a:', cc);
    }
    
    return {
      success: true,
      message: 'Correo enviado exitosamente',
      recipient: recipient,
      cc: cc || null
    };
    
  } catch (error) {
    console.error('Error en sendReminderEmail:', error);
    return {
      success: false,
      error: error.message
    };
  }
}
