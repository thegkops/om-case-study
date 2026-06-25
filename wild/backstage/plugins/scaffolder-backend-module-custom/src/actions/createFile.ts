import { createTemplateAction } from '@backstage/plugin-scaffolder-node';
import fs from 'fs';
import path from 'path';

export function createFileAction() {
  return createTemplateAction<{ filename: string }>({
    id: 'my:custom:action',
    schema: {
      input: {
        required: ['filename'],
        properties: {
          filename: {
            type: 'string',
            title: 'Filename',
            description: 'Name of the file to create in the workspace',
          },
        },
      },
    },
    async handler(ctx) {
      const filePath = path.join(ctx.workspacePath, ctx.input.filename);
      fs.writeFileSync(filePath, '');
      ctx.logger.info(`Created file: ${ctx.input.filename}`);
    },
  });
}
