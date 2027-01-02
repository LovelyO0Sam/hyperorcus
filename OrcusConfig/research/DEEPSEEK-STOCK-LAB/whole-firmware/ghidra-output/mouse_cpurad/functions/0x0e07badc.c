
undefined4 FUN_0e07badc(int param_1,undefined4 param_2)

{
  int *piVar1;
  undefined4 *puVar2;
  undefined4 *puVar3;
  undefined4 uVar4;
  int iVar5;
  undefined4 uVar6;
  ushort uVar7;
  uint uVar8;
  uint uVar9;
  int local_20;
  uint local_1c;
  
  puVar2 = DAT_0e07bc3c;
  piVar1 = DAT_0e07bc34;
  local_20 = DAT_0e07bc34[2];
  if (local_20 == 0) {
    return DAT_0e07bc4c;
  }
  if ((char)DAT_0e07bc34[0x18] == '\x02') {
    DAT_0e07bc3c[0x140] = 1;
    iVar5 = piVar1[3] << 1;
    if (*piVar1 == 0) {
      puVar2[0x18b] = local_20;
      puVar2[0x18c] = iVar5;
      *puVar2 = 1;
      local_20 = param_1;
      local_1c = param_2;
      do {
        iVar5 = FUN_0e07b670(1,0);
        puVar3 = DAT_0e07bc44;
        puVar2 = DAT_0e07bc3c;
      } while (iVar5 == 0);
      DAT_0e07bc3c[1] = 1;
      do {
        iVar5 = FUN_0e07b670(2,puVar3);
      } while (iVar5 == 0);
      puVar2[0x42] = 0;
      puVar2[0x43] = 0;
      puVar2[0x140] = 0;
      return DAT_0e07bc40;
    }
    *(undefined1 *)(piVar1 + 0x18) = 3;
    puVar2[0x18b] = local_20;
  }
  else {
    if ((char)DAT_0e07bc34[0x18] != '\x04') {
      return DAT_0e07bc38;
    }
    DAT_0e07bc3c[0x140] = 1;
    if (*piVar1 == 0) {
      local_1c = (uint)*(byte *)(piVar1 + 0x19);
      local_20 = local_20 + (uint)*(ushort *)(piVar1 + 7) * 2;
      puVar2[0x18b] = local_20;
      puVar2[0x18c] = local_1c << 1;
      *puVar2 = 1;
      do {
        iVar5 = FUN_0e07b670(1,0);
        puVar2 = DAT_0e07bc3c;
      } while (iVar5 == 0);
      if ((char)piVar1[0x1a] != '\0') {
        uVar8 = DAT_0e07bc3c[0x17d];
        for (uVar9 = 0; uVar9 < (1 << (uVar8 & 0xff)) - 1U; uVar9 = uVar9 + 1) {
          puVar2[1] = 1;
          do {
            iVar5 = FUN_0e07b670(4,0);
          } while (iVar5 == 0);
        }
      }
      puVar2 = DAT_0e07bc3c;
      DAT_0e07bc3c[1] = 1;
      do {
        iVar5 = FUN_0e07b670(2,&local_20);
      } while (iVar5 == 0);
      puVar2[0x42] = 0;
      puVar2[0x43] = 0;
      uVar7 = (ushort)*(byte *)(piVar1 + 0x19) + (short)piVar1[7];
      *(ushort *)(piVar1 + 7) = uVar7;
      puVar2 = DAT_0e07bc44;
      if ((uint)uVar7 < (uint)piVar1[3]) {
        uVar4 = DAT_0e07bc48;
      }
      else {
        *(undefined2 *)(piVar1 + 7) = 0;
        uVar4 = puVar2[2];
        uVar6 = puVar2[3];
        piVar1[4] = 0;
        *puVar2 = uVar4;
        puVar2[1] = uVar6;
        uVar4 = DAT_0e07bc40;
      }
      DAT_0e07bc3c[0x140] = 0;
      return uVar4;
    }
    *(undefined1 *)(piVar1 + 0x18) = 5;
    iVar5 = piVar1[3];
    puVar2[0x18b] = local_20;
    iVar5 = iVar5 << 1;
  }
  puVar2[0x18c] = iVar5;
  *puVar2 = 1;
  return DAT_0e07bc40;
}

