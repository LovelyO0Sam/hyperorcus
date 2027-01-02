
undefined1 FUN_0e07f0b0(undefined4 param_1,uint3 param_2)

{
  undefined4 *puVar1;
  undefined4 *puVar2;
  char cVar3;
  undefined4 uStack_c;
  
  puVar1 = DAT_0e07f1bc;
  uStack_c = (uint)param_2;
  FUN_0e07eb54(*DAT_0e07f1bc);
  thunk_FUN_0e085400(0x5dc);
  FUN_0e07efcc(*puVar1);
  thunk_FUN_0e085400(0x5dc);
  puVar2 = DAT_0e07f1c0;
  FUN_0e07eb54(*puVar1);
  FUN_0e07eb54(*puVar2);
  thunk_FUN_0e085400(500);
  FUN_0e07efcc(*puVar2);
  thunk_FUN_0e085400(500);
  FUN_0e07eb54(*puVar2);
  FUN_0e06dae0(0x3a,0x5a);
  FUN_0e07e2f8(0xbc,0);
  cVar3 = '.';
  FUN_0e087e02();
  do {
    thunk_FUN_0e085400(1000);
    cVar3 = cVar3 + -1;
    FUN_0e06db50(0x6c,(int)&uStack_c + 3);
    if (cVar3 == '\0') {
      FUN_0e06dae0(0x7f,0x14);
      FUN_0e06dae0(0x6c,0);
      FUN_0e06dae0(0x7f,0);
      return 0;
    }
  } while (uStack_c._3_1_ != -0x80);
  FUN_0e06dae0(0x22,0);
  FUN_0e06dae0(0x55,0);
  FUN_0e06dae0(0x40,0);
  FUN_0e06dae0(0x68,1);
  FUN_0e06db50(2,(int)&uStack_c + 3);
  FUN_0e06db50(3,(int)&uStack_c + 3);
  FUN_0e06db50(4,(int)&uStack_c + 3);
  FUN_0e06db50(5,(int)&uStack_c + 3);
  FUN_0e06db50(6,(int)&uStack_c + 3);
  FUN_0e06dae0(0x5b,0x40);
  FUN_0e06db50(0x15,DAT_0e07f1c4);
  return 1;
}

