
void FUN_0e071a50(void)

{
  byte bVar1;
  undefined1 *puVar2;
  int iVar3;
  undefined1 uVar4;
  undefined1 *puVar5;
  int iVar6;
  int iVar7;
  uint uVar8;
  int iVar9;
  undefined4 *puVar10;
  
  iVar6 = DAT_0e071bc8;
  puVar2 = DAT_0e071bc4;
  bVar1 = DAT_0e071bc4[5];
  if (bVar1 == 0x80) {
    if ((byte)DAT_0e071bc4[6] == 0) {
      return;
    }
    iVar9 = 0;
    iVar7 = ((byte)DAT_0e071bc4[6] - 1) * 0xe9;
    puVar5 = DAT_0e071bc4 + 9;
    iVar3 = iVar7 + DAT_0e071bc8;
    do {
      if (*(char *)(iVar3 + 0x70) == puVar2[7]) {
        puVar5 = (undefined1 *)
                 FUN_0e088668(puVar5,(uint)(byte)puVar2[8] * 7 + iVar7 + 0x71 + iVar9 * 0x10 + iVar6
                              ,*(byte *)((uint)(byte)puVar2[8] * 7 + iVar7 + iVar9 * 0x10 + iVar6 +
                                        0x72) + 2);
      }
      iVar9 = iVar9 + 1;
      iVar3 = iVar3 + 0x10;
    } while (iVar9 != 8);
    return;
  }
  if (bVar1 < 0x81) {
    if (bVar1 == 1) {
      if ((byte)DAT_0e071bc4[6] != 0) {
        *(bool *)(((byte)DAT_0e071bc4[6] - 1) * 0xe9 + DAT_0e071bc8 + 0xf) = DAT_0e071bc4[7] != '\0'
        ;
        goto LAB_0e071afe;
      }
LAB_0e071ba6:
      uVar4 = 0xa2;
    }
    else {
      if (bVar1 == 3) {
        if ((byte)DAT_0e071bc4[6] != 0) {
          iVar6 = ((byte)DAT_0e071bc4[6] - 1) * 0xe9 + DAT_0e071bc8;
          *(bool *)(iVar6 + 0x12) = DAT_0e071bc4[7] != '\0';
          *(bool *)(iVar6 + 0x13) = puVar2[8] != '\0';
          goto LAB_0e071afe;
        }
      }
      else if (bVar1 == 0) {
        if ((byte)DAT_0e071bc4[6] == 0) {
          return;
        }
        uVar8 = (byte)DAT_0e071bc4[6] - 1;
        iVar9 = uVar8 * 0xe9 + 0x70 + DAT_0e071bc8;
        puVar10 = (undefined4 *)(DAT_0e071bc4 + 9);
        iVar7 = 0;
        do {
          if (*(char *)(iVar9 + iVar7) == puVar2[7]) {
            iVar3 = (short)(ushort)(byte)puVar2[8] * 7 + 0x71 + uVar8 * 0xe9 + iVar7;
            *(undefined4 *)(iVar6 + iVar3) = *puVar10;
            iVar3 = iVar6 + iVar3;
            *(undefined2 *)(iVar3 + 4) = *(undefined2 *)(puVar2 + 0xd);
            *(undefined1 *)(iVar3 + 6) = puVar2[0xf];
            if (uVar8 == *(byte *)(iVar6 + 4)) {
              FUN_0e088668(DAT_0e071bcc,uVar8 * 0xe9 + iVar6 + 0x6f,0x80);
            }
          }
          iVar7 = iVar7 + 0x10;
        } while (iVar7 != 0x80);
LAB_0e071afe:
        FUN_0e07381c(8,0);
        return;
      }
LAB_0e071a6a:
      uVar4 = 0xa3;
    }
    *DAT_0e071bc4 = uVar4;
  }
  else {
    if (bVar1 == 0x81) {
      if ((byte)DAT_0e071bc4[6] == 0) goto LAB_0e071ba6;
      DAT_0e071bc4[7] = *(undefined1 *)(((byte)DAT_0e071bc4[6] - 1) * 0xe9 + DAT_0e071bc8 + 0xf);
      uVar4 = 2;
    }
    else {
      if ((bVar1 != 0x83) || ((byte)DAT_0e071bc4[6] == 0)) goto LAB_0e071a6a;
      iVar6 = ((byte)DAT_0e071bc4[6] - 1) * 0xe9 + DAT_0e071bc8;
      uVar4 = *(undefined1 *)(iVar6 + 0x13);
      DAT_0e071bc4[7] = *(undefined1 *)(iVar6 + 0x12);
      puVar2[8] = uVar4;
      uVar4 = 3;
    }
    puVar2[3] = uVar4;
  }
  return;
}

