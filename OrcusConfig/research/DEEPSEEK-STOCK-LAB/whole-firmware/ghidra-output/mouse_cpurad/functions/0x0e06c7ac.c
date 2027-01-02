
void FUN_0e06c7ac(void)

{
  ushort uVar1;
  ushort *puVar2;
  ushort uVar3;
  
  puVar2 = DAT_0e06c7dc;
  uVar1 = *DAT_0e06c7dc;
  DAT_0e06c7dc[1] = 10;
  uVar3 = uVar1;
  if (uVar1 < 0xff) {
    puVar2[3] = *(ushort *)((int)puVar2 + 9);
    uVar3 = (ushort)*(byte *)((int)puVar2 + 0xb);
  }
  puVar2[2] = 1;
  if (uVar1 < 0xff) {
    *(char *)(puVar2 + 4) = (char)uVar3;
  }
  puVar2[6] = 0x7fff;
  *(undefined1 *)(puVar2 + 7) = 0;
  *puVar2 = 0;
  return;
}

